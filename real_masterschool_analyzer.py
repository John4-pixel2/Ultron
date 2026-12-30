#!/usr/bin/env python3
"""
Real Masterschool Course Analyzer
Connects to actual Masterschool platform to analyze real progress
"""

import asyncio
import json
import time
from datetime import datetime
from playwright.async_api import async_playwright

class RealMasterschoolAnalyzer:
    """Analyze real Masterschool progress via browser automation"""
    
    def __init__(self):
        self.credentials = {
            "email": "johnone@medionmail.com",
            # Note: Password would be handled securely in production
        }
        self.base_url = "https://app.masterschool.com"
        self.real_progress = {}
        
    async def analyze_real_progress(self):
        """Connect to real Masterschool and analyze actual progress"""
        print("## REAL MASTERSCHOOL ANALYZER ##")
        print("=" * 50)
        print("Connecting to actual Masterschool platform...")
        print("")
        
        async with async_playwright() as p:
            # Launch browser with stealth settings
            browser = await p.chromium.launch(
                headless=False,  # Show browser for debugging
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            
            context = await browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            
            page = await context.new_page()
            
            try:
                # Step 1: Navigate to login
                print("Step 1: Navigating to Masterschool login...")
                await page.goto(f"{self.base_url}/campus/auth/login", wait_until="networkidle")
                await page.wait_for_timeout(2000)
                
                # Step 2: Handle login
                print("Step 2: Attempting login...")
                await page.click('button:has-text("Login with email")')
                await page.wait_for_timeout(2000)
                
                # Fill email
                await page.fill('input[type="email"], input[placeholder*="email"], input[name="email"]', self.credentials["email"])
                await page.wait_for_timeout(1000)
                
                # Submit email
                await page.click('button:has-text("Login"), button[type="submit"]')
                await page.wait_for_timeout(5000)
                
                # Check current state
                current_url = page.url
                print(f"Current URL: {current_url}")
                
                if "verify-email" in current_url:
                    print("Email verification required - cannot proceed without manual verification")
                    return await self.analyze_public_content(page)
                
                elif "learn" in current_url or "campus" in current_url:
                    print("Successfully logged in - analyzing real progress...")
                    return await self.analyze_dashboard(page)
                
                else:
                    print("Still on login page - checking for alternative login methods...")
                    return await self.analyze_login_page(page)
                    
            except Exception as e:
                print(f"Error during login: {e}")
                return await self.analyze_public_content(page)
            
            finally:
                await browser.close()
    
    async def analyze_dashboard(self, page):
        """Analyze the main dashboard for real progress"""
        print("\n## ANALYZING REAL DASHBOARD ##")
        print("=" * 50)
        
        # Wait for dashboard to load
        await page.wait_for_timeout(3000)
        
        # Take screenshot for reference
        await page.screenshot(path="real_masterschool_dashboard.png")
        print("Dashboard screenshot saved: real_masterschool_dashboard.png")
        
        # Extract course information
        courses = []
        
        # Look for course cards or elements
        course_selectors = [
            '[data-testid*="course"]',
            '.course-card',
            '[class*="course"]',
            '[class*="track"]',
            '[class*="unit"]',
            'div[class*="progress"]'
        ]
        
        for selector in course_selectors:
            try:
                elements = await page.query_selector_all(selector)
                if elements:
                    print(f"Found {len(elements)} elements with selector: {selector}")
                    
                    for i, element in enumerate(elements[:10]):  # First 10 elements
                        try:
                            text = await element.text_content()
                            if text and len(text.strip()) > 5:  # Skip empty elements
                                courses.append({
                                    "selector": selector,
                                    "index": i,
                                    "text": text.strip()[:200]  # Limit length
                                })
                        except:
                            continue
                    break
            except:
                continue
        
        # Look for progress indicators
        progress_indicators = []
        progress_selectors = [
            '[class*="progress"]',
            '[class*="percentage"]',
            '[data-progress]',
            '.progress-bar',
            '[class*="completion"]'
        ]
        
        for selector in progress_selectors:
            try:
                elements = await page.query_selector_all(selector)
                if elements:
                    print(f"Found {len(elements)} progress elements with selector: {selector}")
                    
                    for i, element in enumerate(elements[:5]):
                        try:
                            text = await element.text_content()
                            if text:
                                progress_indicators.append({
                                    "selector": selector,
                                    "index": i,
                                    "text": text.strip()
                                })
                        except:
                            continue
                    break
            except:
                continue
        
        # Analyze navigation
        navigation = []
        nav_selectors = [
            'nav a',
            '[role="navigation"] a',
            '.nav-link',
            '[class*="nav"] a'
        ]
        
        for selector in nav_selectors:
            try:
                elements = await page.query_selector_all(selector)
                if elements:
                    print(f"Found {len(elements)} navigation elements")
                    
                    for i, element in enumerate(elements[:10]):
                        try:
                            text = await element.text_content()
                            href = await element.get_attribute('href')
                            if text and len(text.strip()) > 2:
                                navigation.append({
                                    "text": text.strip(),
                                    "href": href
                                })
                        except:
                            continue
                    break
            except:
                continue
        
        # Compile results
        real_progress = {
            "timestamp": datetime.now().isoformat(),
            "url": page.url,
            "courses": courses,
            "progress_indicators": progress_indicators,
            "navigation": navigation,
            "analysis_type": "real_dashboard"
        }
        
        # Save results
        with open("real_masterschool_progress.json", "w") as f:
            json.dump(real_progress, f, indent=2)
        
        print(f"\n## REAL PROGRESS ANALYSIS RESULTS ##")
        print(f"Courses found: {len(courses)}")
        print(f"Progress indicators: {len(progress_indicators)}")
        print(f"Navigation items: {len(navigation)}")
        print(f"Results saved to: real_masterschool_progress.json")
        
        return real_progress
    
    async def analyze_public_content(self, page):
        """Analyze public content when login fails"""
        print("\n## ANALYZING PUBLIC CONTENT ##")
        print("=" * 50)
        
        # Try to navigate to learn page
        try:
            await page.goto(f"{self.base_url}/campus/learn", wait_until="networkidle")
            await page.wait_for_timeout(3000)
        except:
            print("Cannot access learn page - analyzing current page...")
        
        # Take screenshot
        await page.screenshot(path="masterschool_public_content.png")
        print("Public content screenshot saved: masterschool_public_content.png")
        
        # Extract any visible course information
        page_title = await page.title()
        page_content = await page.content()
        
        # Look for course names in page content
        course_patterns = [
            "SE101", "SE102", "SE103", "SE104",
            "DS101", "DS102", "DS103", "DS104", 
            "WD101", "WD102", "WD103", "WD104",
            "BA101", "BA102", "BA103", "BA104"
        ]
        
        found_courses = []
        for pattern in course_patterns:
            if pattern in page_content:
                found_courses.append(pattern)
        
        public_analysis = {
            "timestamp": datetime.now().isoformat(),
            "url": page.url,
            "title": page_title,
            "found_courses": found_courses,
            "content_length": len(page_content),
            "analysis_type": "public_content"
        }
        
        # Save results
        with open("masterschool_public_analysis.json", "w") as f:
            json.dump(public_analysis, f, indent=2)
        
        print(f"\n## PUBLIC CONTENT ANALYSIS RESULTS ##")
        print(f"Page title: {page_title}")
        print(f"Course patterns found: {found_courses}")
        print(f"Content length: {len(page_content)} characters")
        print(f"Results saved to: masterschool_public_analysis.json")
        
        return public_analysis
    
    async def analyze_login_page(self, page):
        """Analyze login page for alternative methods"""
        print("\n## ANALYZING LOGIN PAGE ##")
        print("=" * 50)
        
        # Take screenshot
        await page.screenshot(path="masterschool_login_page.png")
        print("Login page screenshot saved: masterschool_login_page.png")
        
        # Look for alternative login options
        login_options = []
        login_selectors = [
            'button',
            'a[href*="login"]',
            '[class*="login"]',
            '[class*="auth"]',
            'form'
        ]
        
        for selector in login_selectors:
            try:
                elements = await page.query_selector_all(selector)
                if elements:
                    print(f"Found {len(elements)} login elements with selector: {selector}")
                    
                    for i, element in enumerate(elements[:10]):
                        try:
                            text = await element.text_content()
                            if text and len(text.strip()) > 2:
                                login_options.append({
                                    "selector": selector,
                                    "index": i,
                                    "text": text.strip()
                                })
                        except:
                            continue
            except:
                continue
        
        login_analysis = {
            "timestamp": datetime.now().isoformat(),
            "url": page.url,
            "login_options": login_options,
            "analysis_type": "login_page"
        }
        
        # Save results
        with open("masterschool_login_analysis.json", "w") as f:
            json.dump(login_analysis, f, indent=2)
        
        print(f"\n## LOGIN PAGE ANALYSIS RESULTS ##")
        print(f"Login options found: {len(login_options)}")
        print(f"Results saved to: masterschool_login_analysis.json")
        
        return login_analysis

async def main():
    """Main function"""
    print("## REAL MASTERSCHOOL ANALYSIS STARTING ##")
    print("=" * 60)
    print("This will connect to the actual Masterschool platform")
    print("and analyze your real course progress.")
    print("")
    
    analyzer = RealMasterschoolAnalyzer()
    
    try:
        results = await analyzer.analyze_real_progress()
        
        print(f"\n## ANALYSIS COMPLETE ##")
        print(f"Analysis type: {results.get('analysis_type', 'unknown')}")
        print(f"Timestamp: {results.get('timestamp')}")
        print(f"URL: {results.get('url', 'N/A')}")
        
        if results.get('courses'):
            print(f"\n## COURSES FOUND ##")
            for course in results['courses'][:5]:
                print(f"- {course['text'][:100]}...")
        
        if results.get('progress_indicators'):
            print(f"\n## PROGRESS INDICATORS ##")
            for progress in results['progress_indicators']:
                print(f"- {progress['text']}")
        
        print(f"\n## NEXT STEPS ##")
        print("1. Check the saved JSON files for detailed analysis")
        print("2. Review screenshots for visual confirmation")
        print("3. Use this data to update automation strategy")
        
    except Exception as e:
        print(f"Analysis failed: {e}")
        print("Check the screenshots and JSON files that were created")

if __name__ == "__main__":
    asyncio.run(main())
