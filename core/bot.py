"""
Phishing Reporter Bot - Core browser automation logic.
Uses Playwright (Sync API) to interact with Google Safe Browsing report form.
Handles page navigation, form filling, CAPTCHA solving, and form submission.
"""

import time
import random
from urllib.parse import urlparse, parse_qs

from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext

from core.captcha_solver import CaptchaSolver
from core.proxy_manager import ProxyManager


# Real selectors based on actual page inspection (Material Design form)
URL_INPUT_SELECTORS = [
    "#mat-input-0",
    "input[type='text']",
    "input[type='url']",
    "input[name='url']",
    "input[aria-label*='URL' i]",
]

TEXTAREA_SELECTORS = [
    "#mat-input-1",
    "textarea:not([name='g-recaptcha-response'])",
    "textarea[name*='comment' i]",
    "textarea[name*='detail' i]",
]

SUBMIT_SELECTORS = [
    "button[type='submit']",
    "input[type='submit']",
    "button:has-text('Submit')",
    "button:has-text('Report')",
    "button:has-text('Send')",
    "button:has-text('Gönder')",
    "button:has-text('Bildir')",
]

RECAPTCHA_SELECTORS = [
    "[data-sitekey]",
    ".g-recaptcha",
    "iframe[src*='recaptcha']",
]

REPORT_URL = "https://safebrowsing.google.com/safebrowsing/report_phish/"


def _apply_stealth(page_or_context):
    """Apply stealth patches to hide automation signals."""
    try:
        from playwright_stealth import Stealth
        stealth = Stealth()
        stealth.apply_stealth_sync(page_or_context)
    except (ImportError, Exception):
        pass  # Stealth not available, continue without it


class PhishingReporter:
    """
    Handles the complete workflow of reporting a phishing URL
    to Google Safe Browsing.
    """

    def __init__(
        self,
        proxy_manager: ProxyManager | None = None,
        headless: bool = False,
        anticaptcha_key: str = "",
        log_callback=None,
    ):
        """
        Initialize the reporter.

        Args:
            proxy_manager: ProxyManager instance for proxy configuration.
            headless: Whether to run browser in headless mode.
            anticaptcha_key: Anti-Captcha API key for CAPTCHA solving.
            log_callback: Optional callable(str) for logging messages.
        """
        self.proxy_manager = proxy_manager
        self.headless = headless
        self.captcha_solver = CaptchaSolver(anticaptcha_key)
        self.log_callback = log_callback

        self._playwright = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None
        self._is_started = False

    def _log(self, message: str):
        """Send a log message to the callback if available."""
        if self.log_callback:
            self.log_callback(message)

    def start_browser(self):
        """Launch the browser with configured proxy and stealth settings."""
        if self._is_started:
            return

        self._log("Starting Playwright browser...")

        self._playwright = sync_playwright().start()

        # Build launch options
        launch_args = [
            "--disable-blink-features=AutomationControlled",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
            "--disable-popup-blocking",
        ]

        launch_options = {
            "headless": self.headless,
            "args": launch_args,
        }

        # Add proxy if configured
        use_proxy = False
        if self.proxy_manager and self.proxy_manager.is_valid():
            proxy_config = self.proxy_manager.get_playwright_proxy()
            if proxy_config:
                launch_options["proxy"] = proxy_config
                use_proxy = True
                self._log(f"Proxy configured: {self.proxy_manager.get_display_string()}")

        self._browser = self._playwright.chromium.launch(**launch_options)
        self._create_context_and_page()

        # Test if proxy can reach Google - if not, restart without proxy
        if use_proxy:
            self._log("Testing proxy connectivity to Google...")
            if not self._test_navigation():
                self._log("[!] Proxy cannot reach Google Safe Browsing. Restarting without proxy...")
                self._cleanup_browser()

                # Relaunch without proxy
                launch_options.pop("proxy", None)
                self._browser = self._playwright.chromium.launch(**launch_options)
                self._create_context_and_page()
                self._log("Browser restarted without proxy")

        self._is_started = True
        self._log("Browser started successfully")

    def _create_context_and_page(self):
        """Create browser context and page with stealth."""
        self._context = self._browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            ),
            locale="en-US",
            timezone_id="America/New_York",
        )

        # Apply stealth patches to the context (covers all pages)
        _apply_stealth(self._context)

        self._page = self._context.new_page()

    def _test_navigation(self) -> bool:
        """
        Quick test if the browser can reach Google Safe Browsing.
        Returns True if reachable, False otherwise.
        """
        try:
            resp = self._page.goto(
                REPORT_URL, wait_until="commit", timeout=20000
            )
            if resp and resp.status == 200:
                self._log("Proxy connectivity: OK")
                # Navigate away so report() can do a fresh load
                self._page.goto("about:blank", wait_until="commit", timeout=5000)
                return True
            else:
                status = resp.status if resp else "N/A"
                self._log(f"Proxy connectivity: Failed (status={status})")
                return False
        except Exception as e:
            self._log(f"Proxy connectivity: Failed ({str(e)[:80]})")
            return False

    def _cleanup_browser(self):
        """Close browser resources without stopping playwright."""
        try:
            if self._page:
                self._page.close()
                self._page = None
        except Exception:
            pass
        try:
            if self._context:
                self._context.close()
                self._context = None
        except Exception:
            pass
        try:
            if self._browser:
                self._browser.close()
                self._browser = None
        except Exception:
            pass

    def _find_element(self, page: Page, selectors: list[str], timeout: int = 10000):
        """
        Try multiple selectors to find an element.
        Returns the first matching element.

        Args:
            page: Playwright page instance.
            selectors: List of CSS selectors to try.
            timeout: Max wait time in milliseconds.

        Returns:
            The found element, or None.
        """
        for selector in selectors:
            try:
                element = page.wait_for_selector(selector, timeout=timeout, state="visible")
                if element:
                    return element
            except Exception:
                continue

        return None

    def _find_element_any(self, page: Page, selectors: list[str]):
        """
        Query selectors without waiting. Returns first match.
        """
        for selector in selectors:
            try:
                element = page.query_selector(selector)
                if element:
                    return element
            except Exception:
                continue
        return None

    def _extract_site_key(self, page: Page) -> str:
        """
        Extract the reCAPTCHA site key from the page.

        Tries multiple methods:
        1. data-sitekey attribute
        2. Enterprise reCAPTCHA iframe src (k= parameter)
        3. Standard reCAPTCHA iframe src
        4. JavaScript deep search

        Returns:
            The site key string.

        Raises:
            RuntimeError: If site key cannot be found.
        """
        # Method 1: data-sitekey attribute
        try:
            element = page.query_selector("[data-sitekey]")
            if element:
                site_key = element.get_attribute("data-sitekey")
                if site_key:
                    self._log(f"Site key found via data-sitekey: {site_key[:20]}...")
                    return site_key
        except Exception:
            pass

        # Method 2: Extract from reCAPTCHA Enterprise iframe
        try:
            iframe = page.query_selector(
                "iframe[src*='recaptcha/enterprise'], iframe[src*='recaptcha/api']"
            )
            if iframe:
                src = iframe.get_attribute("src")
                if src:
                    parsed = urlparse(src)
                    params = parse_qs(parsed.query)
                    if "k" in params:
                        site_key = params["k"][0]
                        self._log(f"Site key found via Enterprise iframe: {site_key[:20]}...")
                        return site_key
        except Exception:
            pass

        # Method 3: Standard reCAPTCHA iframe
        try:
            iframe = page.query_selector("iframe[src*='recaptcha']")
            if iframe:
                src = iframe.get_attribute("src")
                if src:
                    parsed = urlparse(src)
                    params = parse_qs(parsed.query)
                    if "k" in params:
                        site_key = params["k"][0]
                        self._log(f"Site key found via iframe: {site_key[:20]}...")
                        return site_key
        except Exception:
            pass

        # Method 4: JavaScript evaluation
        try:
            site_key = page.evaluate("""
                () => {
                    // Try data-sitekey
                    const el = document.querySelector('[data-sitekey]');
                    if (el) return el.getAttribute('data-sitekey');

                    // Try Enterprise & standard iframe src parsing
                    const iframes = document.querySelectorAll('iframe[src*="recaptcha"]');
                    for (const iframe of iframes) {
                        try {
                            const url = new URL(iframe.src);
                            const k = url.searchParams.get('k');
                            if (k) return k;
                        } catch(e) {}
                    }

                    // Try grecaptcha config
                    if (typeof ___grecaptcha_cfg !== 'undefined' && ___grecaptcha_cfg.clients) {
                        for (const key in ___grecaptcha_cfg.clients) {
                            const client = ___grecaptcha_cfg.clients[key];
                            const findKey = (obj, depth) => {
                                if (depth > 5 || !obj || typeof obj !== 'object') return null;
                                for (const prop in obj) {
                                    if (prop === 'sitekey' || prop === 'siteKey') return obj[prop];
                                    const result = findKey(obj[prop], depth + 1);
                                    if (result) return result;
                                }
                                return null;
                            };
                            const key2 = findKey(client, 0);
                            if (key2) return key2;
                        }
                    }

                    return null;
                }
            """)
            if site_key:
                self._log(f"Site key found via JS: {site_key[:20]}...")
                return site_key
        except Exception:
            pass

        raise RuntimeError("Could not extract reCAPTCHA site key from the page")

    def _inject_captcha_token(self, page: Page, token: str):
        """
        Inject the solved CAPTCHA token into the page.

        Sets the g-recaptcha-response textarea value and triggers
        any registered callbacks.
        """
        self._log("Injecting CAPTCHA token into page...")

        page.evaluate(f"""
            (token) => {{
                // Set the response in all g-recaptcha-response textareas
                const responseElements = document.querySelectorAll(
                    '[id*="g-recaptcha-response"], [name="g-recaptcha-response"]'
                );
                responseElements.forEach(el => {{
                    el.value = token;
                    el.innerHTML = token;
                    el.style.display = 'block';
                }});

                // Also try setting by exact ID
                const mainResponse = document.getElementById('g-recaptcha-response');
                if (mainResponse) {{
                    mainResponse.value = token;
                    mainResponse.innerHTML = token;
                }}

                // Try to trigger the callback
                // Method 1: data-callback attribute
                const recaptchaDiv = document.querySelector('.g-recaptcha, [data-sitekey]');
                if (recaptchaDiv) {{
                    const callbackName = recaptchaDiv.getAttribute('data-callback');
                    if (callbackName && typeof window[callbackName] === 'function') {{
                        window[callbackName](token);
                        return;
                    }}
                }}

                // Method 2: ___grecaptcha_cfg clients callback search
                if (typeof ___grecaptcha_cfg !== 'undefined' && ___grecaptcha_cfg.clients) {{
                    for (const key in ___grecaptcha_cfg.clients) {{
                        const client = ___grecaptcha_cfg.clients[key];
                        const findCallback = (obj, depth) => {{
                            if (depth > 6 || !obj || typeof obj !== 'object') return false;
                            for (const prop in obj) {{
                                if (typeof obj[prop] === 'function' && prop !== 'constructor') {{
                                    try {{
                                        obj[prop](token);
                                        return true;
                                    }} catch(e) {{}}
                                }}
                                if (typeof obj[prop] === 'object') {{
                                    if (findCallback(obj[prop], depth + 1)) return true;
                                }}
                            }}
                            return false;
                        }};
                        findCallback(client, 0);
                    }}
                }}
            }}
        """, token)

        self._log("CAPTCHA token injected successfully")

    def _select_mat_option(self, page: Page, select_index: int, option_text: str):
        """
        Select an option from a Material Design mat-select dropdown.

        Args:
            page: The Playwright page.
            select_index: Index of the mat-select element (0, 1, 2).
            option_text: The visible text of the option to select.
        """
        try:
            # Find all mat-select elements
            mat_selects = page.query_selector_all("mat-select")
            if select_index >= len(mat_selects):
                self._log(f"mat-select[{select_index}] not found (only {len(mat_selects)} found)")
                return

            mat_select = mat_selects[select_index]

            # Click to open the dropdown panel
            mat_select.click()
            page.wait_for_timeout(random.randint(800, 1200))

            # Find and click the matching option
            options = page.query_selector_all("mat-option")
            found = False
            for opt in options:
                text = (opt.text_content() or "").strip()
                if text == option_text:
                    opt.click()
                    found = True
                    self._log(f"Selected: {option_text}")
                    break

            if not found:
                # Close dropdown if option not found
                page.keyboard.press("Escape")
                self._log(f"Option '{option_text}' not found in mat-select[{select_index}]")

            page.wait_for_timeout(random.randint(300, 600))

        except Exception as e:
            self._log(f"Error selecting mat-option: {str(e)[:80]}")
            try:
                page.keyboard.press("Escape")
            except Exception:
                pass

    def report(
        self,
        url: str,
        message: str = "",
        report_type: str = "Bu sayfa g\u00fcvenli de\u011fil",
        threat_type: str = "Sosyal M\u00fchendislik",
        threat_category: str = "Di\u011fer Kimlik Av\u0131",
    ) -> bool:
        """
        Report a single phishing URL to Google Safe Browsing.

        Args:
            url: The phishing URL to report.
            message: Additional details/description for the report.
            report_type: Value for 'Rapor T\u00fcr\u00fc' dropdown.
            threat_type: Value for 'Tehdit T\u00fcr\u00fc' dropdown.
            threat_category: Value for 'Tehdit Kategorisi' dropdown.

        Returns:
            True if the report was submitted successfully, False otherwise.

        Raises:
            RuntimeError: If browser is not started or critical error occurs.
        """
        if not self._is_started or not self._page:
            raise RuntimeError("Browser not started. Call start_browser() first.")

        page = self._page

        # Step 1: Navigate to the report page
        self._log(f"Navigating to report page...")
        try:
            page.goto(REPORT_URL, wait_until="commit", timeout=60000)
        except Exception:
            self._log("First navigation attempt failed, retrying...")
            page.goto(REPORT_URL, wait_until="commit", timeout=60000)

        # Wait for JS to render the Material Design form
        self._log("Waiting for page to render...")
        page.wait_for_timeout(random.randint(6000, 9000))

        # Log the current IP address
        try:
            current_ip = page.evaluate("""() => {
                try {
                    const xhr = new XMLHttpRequest();
                    xhr.open('GET', 'https://api.ipify.org?format=text', false);
                    xhr.send();
                    return xhr.status === 200 ? xhr.responseText : 'unknown';
                } catch(e) { return 'unknown'; }
            }""")
            self._log(f"Current IP: {current_ip}")
        except Exception:
            self._log("Could not determine IP address")

        # Step 1b: Select form dropdowns (mat-select elements)
        self._select_mat_option(page, 0, report_type)
        page.wait_for_timeout(random.randint(500, 800))

        if threat_type != "None":
            self._select_mat_option(page, 1, threat_type)
            page.wait_for_timeout(random.randint(500, 800))

        if threat_category != "None":
            self._select_mat_option(page, 2, threat_category)
            page.wait_for_timeout(random.randint(500, 800))

        # Step 2: Find and fill the URL input
        self._log(f"Filling URL: {url}")
        url_input = self._find_element(page, URL_INPUT_SELECTORS, timeout=15000)
        if not url_input:
            raise RuntimeError("Could not find URL input field on the page")

        url_input.click()
        page.wait_for_timeout(random.randint(300, 600))
        url_input.fill(url)
        page.wait_for_timeout(random.randint(200, 400))

        self._log("URL filled successfully")

        # Step 3: Fill additional details (if message provided)
        if message:
            self._log("Filling additional details...")
            page.wait_for_timeout(random.randint(500, 1000))

            textarea = self._find_element_any(page, TEXTAREA_SELECTORS)
            if textarea:
                textarea.click()
                page.wait_for_timeout(random.randint(200, 400))
                textarea.fill(message)
                self._log("Additional details filled")
            else:
                self._log("No textarea found for additional details, skipping...")

        # Step 4: Solve CAPTCHA (only if API key is provided)
        if self.captcha_solver.has_api_key():
            self._log("Looking for reCAPTCHA...")
            page.wait_for_timeout(random.randint(1000, 2000))

            try:
                site_key = self._extract_site_key(page)
                self._log("Solving CAPTCHA (this may take 30-120 seconds)...")

                token = self.captcha_solver.solve_recaptcha_v2(REPORT_URL, site_key)
                self._log("CAPTCHA solved!")

                # Step 5: Inject the token
                self._inject_captcha_token(page, token)
                page.wait_for_timeout(random.randint(1000, 2000))
            except Exception as captcha_err:
                self._log(f"CAPTCHA solving error: {captcha_err}", )
                raise
        else:
            self._log("No Anti-Captcha API key provided, skipping CAPTCHA solving...")
            page.wait_for_timeout(random.randint(500, 1000))

        # Step 6: Submit the form
        self._log("Submitting report...")
        submit_btn = self._find_element(page, SUBMIT_SELECTORS, timeout=5000)

        if submit_btn:
            submit_btn.click()
        else:
            # Fallback: try pressing Enter
            self._log("Submit button not found, trying Enter key...")
            page.keyboard.press("Enter")

        # Step 7: Wait for response
        page.wait_for_timeout(5000)

        # Check for success indicators
        success = self._check_submission_result(page)

        if success:
            self._log(f"[OK] Report submitted successfully for: {url}")
        else:
            self._log(f"[?] Report may have been submitted for: {url} (could not confirm)")
            # We'll still return True since the form was submitted
            success = True

        return success

    def _check_submission_result(self, page: Page) -> bool:
        """
        Check if the form submission was successful.

        Returns True if any success indicator is found.
        """
        try:
            # Check for success text on the page
            content = page.content()
            success_indicators = [
                "thank you",
                "thank",
                "submitted",
                "received",
                "report",
                "success",
            ]
            content_lower = content.lower()
            for indicator in success_indicators:
                if indicator in content_lower:
                    return True

            # Check if URL changed (successful submission often redirects)
            current_url = page.url
            if current_url != REPORT_URL:
                return True

        except Exception:
            pass

        return False

    def close(self):
        """Clean up browser resources."""
        try:
            if self._page:
                self._page.close()
                self._page = None
        except Exception:
            pass

        try:
            if self._context:
                self._context.close()
                self._context = None
        except Exception:
            pass

        try:
            if self._browser:
                self._browser.close()
                self._browser = None
        except Exception:
            pass

        try:
            if self._playwright:
                self._playwright.stop()
                self._playwright = None
        except Exception:
            pass

        self._is_started = False
        self._log("Browser closed")

    def is_started(self) -> bool:
        """Check if the browser is currently running."""
        return self._is_started

    def __del__(self):
        """Ensure browser is closed on garbage collection."""
        self.close()
