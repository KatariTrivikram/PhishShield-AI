import os
import uuid
import logging
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright, TimeoutError
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

# Base directory for captures
CAPTURE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "sandbox_captures")
os.makedirs(CAPTURE_DIR, exist_ok=True)

def detonate_url(url: str, timeout_ms: int = 15000, user_agent: str = None) -> dict:
    """
    Visits a URL in an isolated headless browser and captures evidence.
    """
    from urllib.parse import urlparse, urlunparse, quote
    
    # Default user agent mimics standard Chrome
    if not user_agent:
        user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
        
    # Quick validation
    parsed = urlparse(url)
    if parsed.scheme not in ["http", "https"]:
        return {
            "final_url": None,
            "redirect_chain": "[]",
            "screenshot_path": None,
            "page_title": None,
            "page_text_excerpt": None,
            "status": "error",
            "error_detail": "Invalid URL scheme"
        }
        
    # URL-encode query parameters to prevent Playwright/Chromium malformed URL errors
    if parsed.query:
        encoded_query = quote(parsed.query, safe="=&")
        url = urlunparse((parsed.scheme, parsed.netloc, parsed.path, parsed.params, encoded_query, parsed.fragment))

    capture_id = str(uuid.uuid4())
    screenshot_path = os.path.join(CAPTURE_DIR, f"{capture_id}.png")
    
    redirects = []

    try:
        with sync_playwright() as p:
            # Launch chromium with security restrictions
            browser = p.chromium.launch(
                headless=True,
                args=[
                    '--disable-web-security',
                    '--disable-features=IsolateOrigins,site-per-process',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-accelerated-2d-canvas',
                    '--no-first-run',
                    '--no-zygote',
                    '--single-process',
                    '--disable-gpu'
                ]
            )
            
            # Create isolated context
            context = browser.new_context(
                ignore_https_errors=True,
                java_script_enabled=False, # Restrict JS for safety
                accept_downloads=False,
                user_agent=user_agent
            )
            
            # Prevent downloads strictly
            context.on("download", lambda download: download.cancel())
            
            page = context.new_page()
            
            # Track redirects
            page.on("request", lambda req: redirects.append(req.url) if req.is_navigation_request() else None)
            
            # Default timeout for page operations
            page.set_default_timeout(timeout_ms)
            
            try:
                # Navigate
                response = page.goto(url, wait_until="load")
                
                # Check if it was unreachable
                if response is None:
                    status = "unreachable"
                else:
                    status = "success" if response.ok else "error"
                
                # Take screenshot
                page.screenshot(path=screenshot_path, full_page=True)
                
                # Get title and text
                page_title = page.title()
                # Get inner text (up to 500 chars)
                page_text_excerpt = page.inner_text("body")[:500] if page.query_selector("body") else ""
                
                final_url = page.url
                
            except TimeoutError:
                status = "timeout"
                final_url = page.url
                page_title = None
                page_text_excerpt = None
                
            except Exception as e:
                logger.error(f"Sandbox navigation error: {e}")
                status = "unreachable"
                final_url = None
                page_title = None
                page_text_excerpt = None


                
            finally:
                browser.close()
                
            return {
                "final_url": final_url,
                "redirect_chain": redirects,
                "screenshot_path": screenshot_path if os.path.exists(screenshot_path) else None,
                "page_title": page_title,
                "page_text_excerpt": page_text_excerpt,
                "status": status
            }
            
    except Exception as e:
        logger.error(f"Sandbox browser error: {e}")
        return {
            "final_url": None,
            "redirect_chain": [],
            "screenshot_path": None,
            "page_title": None,
            "page_text_excerpt": None,
            "status": "error"
        }

