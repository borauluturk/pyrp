"""
CAPTCHA Solver - Anti-Captcha integration for reCAPTCHA v2 solving.
Uses the anticaptchaofficial library for API communication.
"""

import time


class CaptchaSolver:
    """Solves reCAPTCHA v2 challenges using the Anti-Captcha service."""

    def __init__(self, api_key: str = ""):
        """
        Initialize with Anti-Captcha API key.

        Args:
            api_key: Your Anti-Captcha API key.
        """
        self.api_key = api_key.strip()

    def solve_recaptcha_v2(self, website_url: str, site_key: str) -> str:
        """
        Solve a reCAPTCHA v2 challenge and return the response token.

        Args:
            website_url: The URL of the page containing the reCAPTCHA.
            site_key: The reCAPTCHA site key (data-sitekey attribute).

        Returns:
            The g-recaptcha-response token string.

        Raises:
            RuntimeError: If the CAPTCHA solving fails.
            ValueError: If API key or parameters are missing.
        """
        if not self.api_key:
            raise ValueError("Anti-Captcha API key is not set")

        if not website_url:
            raise ValueError("Website URL is required")

        if not site_key:
            raise ValueError("reCAPTCHA site key is required")

        try:
            from anticaptchaofficial.recaptchav2proxyless import recaptchaV2Proxyless
        except ImportError:
            raise RuntimeError(
                "anticaptchaofficial package is not installed. "
                "Run: pip install anticaptchaofficial"
            )

        solver = recaptchaV2Proxyless()
        solver.set_verbose(0)  # Suppress debug output
        solver.set_key(self.api_key)
        solver.set_website_url(website_url)
        solver.set_website_key(site_key)

        # Set soft timeout (max wait time in seconds)
        solver.set_soft_id(0)

        token = solver.solve_and_return_solution()

        if token == 0:
            error_code = solver.error_code if hasattr(solver, 'error_code') else "unknown"
            raise RuntimeError(f"CAPTCHA solving failed: {error_code}")

        return token

    def solve_recaptcha_v2_with_proxy(
        self,
        website_url: str,
        site_key: str,
        proxy_type: str,
        proxy_address: str,
        proxy_port: int,
        proxy_login: str = "",
        proxy_password: str = ""
    ) -> str:
        """
        Solve reCAPTCHA v2 using a proxy for better success rates.

        Args:
            website_url: The URL of the page containing the reCAPTCHA.
            site_key: The reCAPTCHA site key.
            proxy_type: Proxy type ('http', 'socks4', 'socks5').
            proxy_address: Proxy IP address.
            proxy_port: Proxy port number.
            proxy_login: Proxy username (optional).
            proxy_password: Proxy password (optional).

        Returns:
            The g-recaptcha-response token string.

        Raises:
            RuntimeError: If the CAPTCHA solving fails.
        """
        if not self.api_key:
            raise ValueError("Anti-Captcha API key is not set")

        try:
            from anticaptchaofficial.recaptchav2task import recaptchaV2Task
        except ImportError:
            raise RuntimeError(
                "anticaptchaofficial package is not installed. "
                "Run: pip install anticaptchaofficial"
            )

        solver = recaptchaV2Task()
        solver.set_verbose(0)
        solver.set_key(self.api_key)
        solver.set_website_url(website_url)
        solver.set_website_key(site_key)
        solver.set_proxy_type(proxy_type)
        solver.set_proxy_address(proxy_address)
        solver.set_proxy_port(proxy_port)

        if proxy_login:
            solver.set_proxy_login(proxy_login)
        if proxy_password:
            solver.set_proxy_password(proxy_password)

        token = solver.solve_and_return_solution()

        if token == 0:
            error_code = solver.error_code if hasattr(solver, 'error_code') else "unknown"
            raise RuntimeError(f"CAPTCHA solving failed: {error_code}")

        return token

    def get_balance(self) -> float:
        """
        Check the Anti-Captcha account balance.

        Returns:
            Account balance in USD.

        Raises:
            RuntimeError: If balance check fails.
        """
        if not self.api_key:
            raise ValueError("Anti-Captcha API key is not set")

        try:
            from anticaptchaofficial.antinetworking import antiNetworking
        except ImportError:
            raise RuntimeError("anticaptchaofficial package is not installed")

        client = antiNetworking()
        client.client_key = self.api_key

        response = client.make_request("getBalance")

        if response is None:
            raise RuntimeError("Failed to get balance: No response")

        if "errorId" in response and response["errorId"] != 0:
            error = response.get("errorDescription", "Unknown error")
            raise RuntimeError(f"Balance check failed: {error}")

        return float(response.get("balance", 0.0))

    def set_api_key(self, api_key: str):
        """Update the API key."""
        self.api_key = api_key.strip()

    def has_api_key(self) -> bool:
        """Check if an API key is set."""
        return bool(self.api_key)
