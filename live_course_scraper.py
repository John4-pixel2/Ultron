#!/usr/bin/env python3
"""
LIVE Course Scraper - NO SIMULATION
Öffnet Masterschool My Items mit echtem Browser und extrahiert echte Course URLs.
"""

import json
import time
import os
from datetime import datetime
from urllib.parse import urljoin

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options


def load_tokens():
    """Load JWT tokens from file."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    token_files = [
        os.path.join(script_dir, "masterschool_tokens.json"),
        os.path.join(script_dir, ".knowledge/masterschool_tokens.json"),
        os.path.join(script_dir, "masterschool_jwt.json"),
        "masterschool_tokens.json",
        ".knowledge/masterschool_tokens.json",
        "masterschool_jwt.json"
    ]
    for f in token_files:
        if os.path.exists(f):
            try:
                with open(f, 'r') as fh:
                    data = json.load(fh)
                    if isinstance(data, dict) and 'token' in data:
                        return data['token']
                    elif isinstance(data, str):
                        return data
            except Exception:
                pass
    return None


def get_login_proxy_url(token: str) -> str:
    """Build login proxy URL."""
    return f"https://app.masterschool.com/campus/login-proxy/{token}/false"


def create_driver(headless: bool = True):
    """Create Chrome driver with JS support."""
    chrome_options = Options()
    if headless:
        chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    # Prefer system chromedriver
    chromedriver_path = os.environ.get("CHROMEDRIVER_PATH", "/Users/johannesschreiber/bin/chromedriver")
    if os.path.exists(chromedriver_path):
        service = Service(chromedriver_path)
    else:
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())

    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.set_page_load_timeout(30)
    return driver


def wait_for_react_render(driver, timeout=20):
    """Wait until React/JS app renders content beyond empty #root."""
    print("⏳ Waiting for React app to render...")
    try:
        WebDriverWait(driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
        time.sleep(3)  # Extra wait for React hydration
        # Check if body has more than just noscript + empty root
        body_html = driver.find_element(By.TAG_NAME, "body").get_attribute("innerHTML")
        if len(body_html) > 200:  # More than just skeleton
            print("✅ Page rendered with content")
            return True
    except Exception as e:
        print(f"⚠️ Wait issue: {e}")
    return False


def extract_course_links(driver):
    """Extract actual course/lesson links from My Items page."""
    links = []
    selectors = [
        "a[href*='unit']",
        "a[href*='lesson']",
        "a[href*='course']",
        "[data-testid*='course'] a",
        "[data-testid*='lesson'] a",
        ".course-card a",
        ".lesson-card a",
        "a[href*='/campus/']",
    ]

    for sel in selectors:
        try:
            elems = driver.find_elements(By.CSS_SELECTOR, sel)
            for el in elems:
                href = el.get_attribute("href")
                text = el.text.strip()
                if href and ("unit" in href or "lesson" in href or "course" in href):
                    links.append({
                        "url": href,
                        "text": text,
                        "selector": sel
                    })
        except Exception:
            pass

    # Deduplicate by URL
    seen = set()
    unique = []
    for l in links:
        if l["url"] not in seen:
            seen.add(l["url"])
            unique.append(l)
    return unique


def extract_text_content(driver):
    """Extract visible text to identify courses."""
    try:
        # Try to find text mentioning SE101, SE103, etc.
        body_text = driver.find_element(By.TAG_NAME, "body").text
        return body_text[:2000]
    except Exception:
        return ""


def classify_from_text(text: str) -> str:
    """Classify if content is software or career."""
    text_lower = text.lower()
    software_keywords = [
        "python", "javascript", "html", "css", "react", "node",
        "sql", "database", "api", "git", "github", "docker",
        "programming", "coding", "developer", "software",
        "algorithm", "data structure", "framework", "library",
        "se101", "se103", "se201", "se202", "se301",
        "tech foundations", "technical", "engineering"
    ]
    career_keywords = [
        "cv", "resume", "linkedin", "interview", "job search",
        "career", "networking", "soft skills", "communication",
        "personal brand", "portfolio", "salary negotiation",
        "se106"
    ]

    sw_score = sum(1 for k in software_keywords if k in text_lower)
    cr_score = sum(1 for k in career_keywords if k in text_lower)

    if sw_score > cr_score:
        return "software"
    elif cr_score > sw_score:
        return "career"
    return "unknown"


def main():
    print("=" * 60)
    print("LIVE MASTERSCHOOL COURSE SCRAPER - NO SIMULATION")
    print("=" * 60)

    token = load_tokens()
    if not token:
        print("❌ No JWT token found. Run masterschool_login.py first.")
        return

    login_url = get_login_proxy_url(token)
    my_items_url = "https://app.masterschool.com/campus/my-items"

    driver = None
    try:
        print("\n🔧 Creating Chrome driver...")
        driver = create_driver(headless=True)

        print(f"🌐 Navigating to login proxy...")
        driver.get(login_url)
        time.sleep(5)

        print(f"📂 Navigating to My Items...")
        driver.get(my_items_url)
        time.sleep(5)

        # Wait for JS render
        if not wait_for_react_render(driver, timeout=15):
            print("⚠️ React may not have rendered fully, trying anyway...")

        out_dir = os.path.dirname(os.path.abspath(__file__))

        # Save screenshot for verification
        screenshot_path = os.path.join(out_dir, f"live_my_items_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        driver.save_screenshot(screenshot_path)
        print(f"📸 Screenshot saved: {screenshot_path}")

        # Save page source for analysis
        html_path = os.path.join(out_dir, f"live_my_items_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print(f"📄 HTML saved: {html_path}")

        # Extract course links
        print("\n🔍 Extracting course links...")
        links = extract_course_links(driver)
        print(f"Found {len(links)} unique course/lesson links")

        # Extract text content
        text = extract_text_content(driver)
        classification = classify_from_text(text)

        # Build result
        result = {
            "timestamp": datetime.now().isoformat(),
            "simulation": False,
            "page_title": driver.title,
            "current_url": driver.current_url,
            "classification": classification,
            "course_links": links,
            "text_sample": text[:1000],
            "screenshot": screenshot_path,
            "html_source": html_path
        }

        output_file = os.path.join(out_dir, f"live_course_discovery_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"\n✅ LIVE RESULTS saved to: {output_file}")
        print(f"   Links found: {len(links)}")
        print(f"   Classification: {classification}")

        if links:
            print("\n📋 FIRST 5 LINKS:")
            for i, l in enumerate(links[:5], 1):
                print(f"   {i}. {l['text'][:60] if l['text'] else 'No text'} -> {l['url'][:80]}")

    except Exception as e:
        print(f"\n❌ LIVE SCRAPER ERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if driver:
            driver.quit()
            print("\n🚪 Browser closed.")


if __name__ == "__main__":
    main()
