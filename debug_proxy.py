"""
Quick proxy debug - test proxy at CONTEXT level vs BROWSER level.
Also test with ignore_https_errors and different approaches.
"""
import time
from playwright.sync_api import sync_playwright

PROXY_STRING = input("Enter proxy (ip:port:user:pass): ").strip()
parts = PROXY_STRING.split(":", 3)
PROXY_HOST = parts[0]
PROXY_PORT = parts[1]
PROXY_USER = parts[2] if len(parts) > 2 else ""
PROXY_PASS = parts[3] if len(parts) > 3 else ""

PROXY_CONFIG = {
    "server": f"http://{PROXY_HOST}:{PROXY_PORT}",
}
if PROXY_USER:
    PROXY_CONFIG["username"] = PROXY_USER
if PROXY_PASS:
    PROXY_CONFIG["password"] = PROXY_PASS

print(f"\nProxy config: {PROXY_CONFIG}")

URL = "https://safebrowsing.google.com/safebrowsing/report_phish/"

pw = sync_playwright().start()

# ============ TEST 1: Proxy at BROWSER level ============
print("\n" + "="*50)
print("TEST 1: Proxy at BROWSER launch level")
print("="*50)
try:
    browser = pw.chromium.launch(
        headless=False,
        args=["--disable-blink-features=AutomationControlled"],
        proxy=PROXY_CONFIG,
    )
    page = browser.new_page()
    t0 = time.time()
    resp = page.goto(URL, wait_until="commit", timeout=25000)
    print(f"  [OK] {time.time()-t0:.1f}s, status={resp.status if resp else 'N/A'}")
    page.wait_for_timeout(3000)
    print(f"  Title: {page.title()}")
    browser.close()
except Exception as e:
    print(f"  [FAIL] {str(e)[:120]}")
    try:
        browser.close()
    except:
        pass

# ============ TEST 2: Proxy at CONTEXT level ============
print("\n" + "="*50)
print("TEST 2: Proxy at CONTEXT level")
print("="*50)
try:
    browser = pw.chromium.launch(
        headless=False,
        args=["--disable-blink-features=AutomationControlled"],
    )
    context = browser.new_context(
        proxy=PROXY_CONFIG,
        ignore_https_errors=True,
        viewport={"width": 1366, "height": 768},
    )
    page = context.new_page()
    t0 = time.time()
    resp = page.goto(URL, wait_until="commit", timeout=25000)
    print(f"  [OK] {time.time()-t0:.1f}s, status={resp.status if resp else 'N/A'}")
    page.wait_for_timeout(3000)
    print(f"  Title: {page.title()}")
    browser.close()
except Exception as e:
    print(f"  [FAIL] {str(e)[:120]}")
    try:
        browser.close()
    except:
        pass

# ============ TEST 3: Proxy via --proxy-server arg ============
print("\n" + "="*50)
print("TEST 3: Proxy via Chromium --proxy-server arg")
print("="*50)
try:
    browser = pw.chromium.launch(
        headless=False,
        args=[
            "--disable-blink-features=AutomationControlled",
            f"--proxy-server=http://{PROXY_HOST}:{PROXY_PORT}",
        ],
    )
    context = browser.new_context(
        http_credentials={"username": PROXY_USER, "password": PROXY_PASS} if PROXY_USER else None,
        ignore_https_errors=True,
        viewport={"width": 1366, "height": 768},
    )
    page = context.new_page()
    t0 = time.time()
    resp = page.goto(URL, wait_until="commit", timeout=25000)
    print(f"  [OK] {time.time()-t0:.1f}s, status={resp.status if resp else 'N/A'}")
    page.wait_for_timeout(3000)
    print(f"  Title: {page.title()}")
    browser.close()
except Exception as e:
    print(f"  [FAIL] {str(e)[:120]}")
    try:
        browser.close()
    except:
        pass

# ============ TEST 4: Simple httpbin test to verify proxy works at all ============
print("\n" + "="*50)
print("TEST 4: Proxy basic connectivity (httpbin.org)")
print("="*50)
try:
    browser = pw.chromium.launch(
        headless=True,
        proxy=PROXY_CONFIG,
    )
    page = browser.new_page()
    t0 = time.time()
    page.goto("https://httpbin.org/ip", wait_until="commit", timeout=15000)
    page.wait_for_timeout(2000)
    body = page.inner_text("body")
    print(f"  [OK] {time.time()-t0:.1f}s | IP: {body.strip()}")
    browser.close()
except Exception as e:
    print(f"  [FAIL] {str(e)[:120]}")
    try:
        browser.close()
    except:
        pass

# ============ TEST 5: Direct (no proxy) to verify page loads ============
print("\n" + "="*50)
print("TEST 5: No proxy (direct) - baseline")
print("="*50)
try:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    t0 = time.time()
    resp = page.goto(URL, wait_until="commit", timeout=15000)
    page.wait_for_timeout(3000)
    print(f"  [OK] {time.time()-t0:.1f}s, status={resp.status if resp else 'N/A'}, title={page.title()}")
    browser.close()
except Exception as e:
    print(f"  [FAIL] {str(e)[:120]}")
    try:
        browser.close()
    except:
        pass

pw.stop()
print("\nAll tests complete!")
