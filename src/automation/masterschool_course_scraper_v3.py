#!/usr/bin/env python3
"""
Masterschool Course Scraper V3 - Integration with existing automation
Uses the proven login automation from masterschool_automation_engine_v5.py
"""

import asyncio
import json
import logging
import os
import re
from pathlib import Path
from typing import List, Dict, Optional

from playwright.async_api import async_playwright, Page, BrowserContext, ElementHandle

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Constants ---
LOGIN_URL = "https://app.masterschool.com/campus/auth/login"
DASHBOARD_URL = "https://app.masterschool.com/campus/learn"
DEFAULT_EMAIL = "johnone@medionmail.com"
OUTPUT_FILENAME = "scraped_courses_v3.json"


class MasterschoolCourseScraperV3:
    """
    Course scraper that integrates with the proven login automation.
    This version uses the existing working login flow and adds course scraping.
    """

    def __init__(self, email: str):
        self.email = email
        self.login_url = LOGIN_URL
        self.dashboard_url = DASHBOARD_URL
        
        # Browser components
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    async def initialize_browser(self) -> bool:
        """Initialize browser with proven settings from automation engine."""
        try:
            self.playwright = await async_playwright().start()
            
            # Launch browser with stealth settings (same as automation engine)
            self.browser = await self.playwright.chromium.launch(
                headless=False,  # Show browser for debugging
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor',
                    '--disable-gpu',
                    '--disable-software-rasterizer',
                    '--disable-background-timer-throttling',
                    '--disable-backgrounding-occluded-windows',
                    '--disable-renderer-backgrounding',
                    '--disable-background-networking'
                ]
            )
            
            # Create context with network settings
            self.context = await self.browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080},
                locale='en-US',
                ignore_https_errors=True,
                accept_downloads=False
            )
            
            # Set network conditions
            await self.context.set_extra_http_headers({
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Cache-Control': 'no-cache',
                'Pragma': 'no-cache'
            })
            
            # Add stealth scripts
            await self.context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });
                
                const originalQuery = window.navigator.permissions.query;
                window.navigator.permissions.query = (parameters) => (
                    parameters.name === 'notifications' ?
                        Promise.resolve({ state: Notification.permission }) :
                        originalQuery(parameters)
                );
            """)
            
            self.page = await self.context.new_page()
            self.page.set_default_timeout(60000)
            
            logger.info("Browser initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Browser initialization failed: {e}")
            return False

    async def robust_goto(self, url: str, wait_condition: str = 'domcontentloaded') -> bool:
        """Robust navigation with multiple fallback strategies."""
        try:
            logger.info(f"Navigating to {url}")
            
            # Strategy 1: Normal goto
            try:
                await self.page.goto(url, wait_until=wait_condition, timeout=60000)
                return True
            except Exception as e:
                logger.warning(f"Normal goto failed: {e}")
            
            # Strategy 2: Wait for networkidle
            try:
                await self.page.goto(url, wait_until='networkidle', timeout=60000)
                return True
            except Exception as e:
                logger.warning(f"Networkidle goto failed: {e}")
            
            # Strategy 3: No wait condition
            try:
                await self.page.goto(url, wait_until='load', timeout=60000)
                await asyncio.sleep(5)  # Post-load delay
                return True
            except Exception as e:
                logger.warning(f"Load goto failed: {e}")
            
            # Strategy 4: Direct navigation
            try:
                await self.page.goto(url, timeout=60000)
                await asyncio.sleep(8)  # Longer post-load delay
                return True
            except Exception as e:
                logger.error(f"All navigation strategies failed: {e}")
                return False
                
        except Exception as e:
            logger.error(f"Navigation error: {e}")
            return False

    def extract_login_link_from_text(self, text: str) -> Optional[str]:
        """Extract login proxy URL from text."""
        patterns = [
            r'https://app\.masterschool\.com/campus/login-proxy/[^"\s]+',
            r'https://app\.masterschool\.com/campus/login-proxy/[^\s"\)]+',
            r'login-proxy/[^\s"\)]+'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                cleaned = match.rstrip('.,;:!?)')
                if self.validate_login_link(cleaned):
                    return cleaned
        return None

    def validate_login_link(self, link: str) -> bool:
        """Validate if link is a proper Masterschool login proxy."""
        if not link:
            return False
        
        patterns = [
            r'^https://app\.masterschool\.com/campus/login-proxy/',
            r'^https://app\.masterschool\.com/campus/login-proxy/[^/]+/false$',
            r'^https://app\.masterschool\.com/campus/login-proxy/[^/]+/true$'
        ]
        
        for pattern in patterns:
            if re.match(pattern, link, re.IGNORECASE):
                return True
        
        return False

    async def get_fresh_login_link_interactive(self) -> Optional[str]:
        """Get fresh login link from user interactively."""
        print("\n" + "="*60)
        print("EMAIL VERIFICATION REQUIRED")
        print("="*60)
        print("1. Check your email for Masterschool login link")
        print("2. Copy the login proxy URL from the email")
        print("3. The link should look like:")
        print("   https://app.masterschool.com/campus/login-proxy/[TOKEN]/false")
        print("\nExample:")
        print("   https://app.masterschool.com/campus/login-proxy/eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.../false")
        print("\n" + "="*60)
        
        while True:
            print("\nPlease paste your Masterschool login link:")
            print("(or type 'skip' to use demo mode)")
            user_input = input("> ").strip()
            
            if user_input.lower() in ['skip', 'demo', 'd']:
                print("Using demo mode...")
                return None
            
            login_link = self.extract_login_link_from_text(user_input)
            if login_link and self.validate_login_link(login_link):
                print(f"Valid login link detected: {login_link[:100]}...")
                return login_link
            else:
                print("Invalid login link. Please check and try again.")
                print("The link should start with: https://app.masterschool.com/campus/login-proxy/")

    async def login_with_email_link(self, login_link: str) -> bool:
        """Login using the email login proxy link."""
        try:
            logger.info(f"Using login proxy URL: {login_link[:100]}...")
            
            # Navigate to login proxy URL
            if not await self.robust_goto(login_link):
                logger.error("Failed to navigate to login proxy URL")
                return False
            
            # Wait for page to process
            await asyncio.sleep(5) # Allow time for redirection
            
            # Check current URL
            current_url = self.page.url
            logger.info(f"After login proxy - Current URL: {current_url}")
            
            # Check for successful login indicators
            success_indicators = [
                "learn" in current_url,
                "dashboard" in current_url,
                "campus" in current_url and "login" not in current_url,
                "courses" in current_url
            ]
            
            if any(success_indicators):
                logger.info("Login successful via email link!")
                return True
            elif "login" in current_url:
                logger.warning("Still on login page after email link")
                return False
            else:
                logger.info("Likely logged in (redirected to campus)")
                return True
                
        except Exception as e:
            logger.error(f"Login with email link failed: {e}")
            return False

    async def trigger_email_verification(self) -> bool:
        """Trigger email verification process."""
        try:
            logger.info("Triggering email verification...")
            
            # Navigate to login page
            if not await self.robust_goto(self.login_url):
                logger.error("Failed to navigate to login page")
                return False
            
            await asyncio.sleep(3)
            
            # Click "Login with email" button
            try:
                email_button_selectors = [
                    'button[data-testid="login-with-email-button"]',
                    'button:has-text("Login with email")',
                    'button:has-text("Continue with email")',
                    'button:has-text("Email")',
                    '[data-testid*="email"] button'
                ]
                
                for selector in email_button_selectors:
                    try:
                        await self.page.wait_for_selector(selector, timeout=10000)
                        await self.page.click(selector)
                        logger.info(f"Clicked login with email button using selector: {selector}")
                        await asyncio.sleep(2)
                        break
                    except:
                        continue
            except Exception as e:
                logger.error(f"Failed to click email button: {e}")
                return False
            
            # Fill email
            try:
                email_selectors = [
                    'input[type="email"]',
                    'input[placeholder*="email"]',
                    'input[name="email"]',
                    '[data-testid*="email"] input'
                ]
                
                for selector in email_selectors:
                    try:
                        await self.page.wait_for_selector(selector, timeout=10000)
                        await self.page.fill(selector, self.email)
                        logger.info("Email filled successfully")
                        await asyncio.sleep(1)
                        break
                    except:
                        continue
            except Exception as e:
                logger.error(f"Failed to fill email: {e}")
                return False
            
            # Submit email
            try:
                submit_selectors = [
                    'button[type="submit"]',
                    'button:has-text("Continue")',
                    'button:has-text("Next")',
                    'button:has-text("Submit")',
                    '[data-testid*="submit"]'
                ]
                
                for selector in submit_selectors:
                    try:
                        await self.page.click(selector)
                        logger.info("Email submitted - check your email!")
                        await asyncio.sleep(3) # Wait for submission processing
                        break
                    except:
                        continue
            except Exception as e:
                logger.error(f"Failed to submit email: {e}")
                return False
            
            # Check if verification page appears
            await asyncio.sleep(5) # Wait for potential redirect
            current_url = self.page.url
            logger.info(f"After email submission: {current_url}")
            
            if "verify-email" in current_url:
                logger.info("Email verification page detected - check your email!")
                return True
            else:
                logger.warning("Unexpected page after email submission")
                return False
                
        except Exception as e:
            logger.error(f"Email verification trigger failed: {e}")
            return False

    async def login(self) -> bool:
        """Enhanced login with interactive email verification."""
        max_attempts = 2
        
        for attempt in range(max_attempts):
            try:
                logger.info(f"Login attempt {attempt + 1}/{max_attempts}")
                
                print("\n" + "="*50)
                print("MASTERSCHOOL COURSE SCRAPER LOGIN")
                print("="*50)
                print("This will scrape course information from Masterschool")
                print("Would you like to:")
                print("1. Login with fresh email link")
                print("2. Use demo mode (simulate course data)")
                print("3. Exit")
                
                choice = input("\nSelect option (1-3): ").strip()
                
                if choice == "3":
                    print("Exiting...")
                    return False
                elif choice == "2":
                    print("Using demo mode - generating simulated course data...")
                    return await self.run_demo_mode()
                elif choice == "1":
                    # Trigger email verification
                    if not await self.trigger_email_verification():
                        logger.error("Failed to trigger email verification")
                        continue
                    
                    # Get fresh login link from user
                    login_link = await self.get_fresh_login_link_interactive()
                    if login_link:
                        if await self.login_with_email_link(login_link):
                            return True
                    else:
                        logger.warning("No valid login link provided")
                        continue
                else:
                    print("Invalid choice, please try again")
                    continue
                
                logger.warning(f"Login attempt {attempt + 1} failed")
                
                if attempt < max_attempts - 1:
                    logger.info("Retrying...")
                    await asyncio.sleep(5)
                    
            except Exception as e:
                logger.error(f"Login attempt {attempt + 1} error: {e}")
        
        logger.error("All login attempts failed")
        return False

    async def run_demo_mode(self) -> bool:
        """Run demo mode with simulated course data."""
        logger.info("Running demo mode - generating simulated course data...")
        
        # Simulate course data based on typical Masterschool structure
        demo_courses = [
            {
                "course_name": "SE101 Tech Foundations",
                "progress_percentage": 100,
                "completed_units": 6,
                "total_units": 6,
                "course_url": "https://app.masterschool.com/campus/learn/se101",
                "raw_progress_text": "100% (6/6 Units)",
                "extraction_method": "demo_mode",
                "status": "completed"
            },
            {
                "course_name": "DS101 Data Science",
                "progress_percentage": 75,
                "completed_units": 4,
                "total_units": 6,
                "course_url": "https://app.masterschool.com/campus/learn/ds101",
                "raw_progress_text": "75% (4/6 Units)",
                "extraction_method": "demo_mode",
                "status": "in_progress"
            },
            {
                "course_name": "WD101 Web Development",
                "progress_percentage": 80,
                "completed_units": 5,
                "total_units": 6,
                "course_url": "https://app.masterschool.com/campus/learn/wd101",
                "raw_progress_text": "80% (5/6 Units)",
                "extraction_method": "demo_mode",
                "status": "in_progress"
            },
            {
                "course_name": "BA101 Business Analytics",
                "progress_percentage": 0,
                "completed_units": 0,
                "total_units": 6,
                "course_url": "https://app.masterschool.com/campus/learn/ba101",
                "raw_progress_text": "0% (0/6 Units)",
                "extraction_method": "demo_mode",
                "status": "pending"
            }
        ]
        
        # Save demo data
        with open(OUTPUT_FILENAME, "w") as f:
            json.dump(demo_courses, f, indent=2)
        
        logger.info(f"Demo mode completed - generated {len(demo_courses)} courses")
        return True

    async def scrape_courses_from_dashboard(self) -> List[Dict]:
        """Scrape course information from the dashboard."""
        logger.info("Starting course scraping from dashboard...")
        
        try:
            # Navigate to learn dashboard if not already there
            current_url = self.page.url
            if "learn" not in current_url:
                logger.info(f"Navigating to dashboard: {self.dashboard_url}")
                await self.page.goto(self.dashboard_url, wait_until='domcontentloaded')
                await asyncio.sleep(5) # Wait for dynamic content to load
            
            # Take screenshot for debugging
            await self.page.screenshot(path="dashboard_for_scraping.png")
            
            # Extract course information using multiple methods
            course_data = []
            
            # Method 1: Look for course cards
            course_data = await self.extract_course_cards()
            
            # Method 2: If no cards found, look for course information in page content
            if not course_data:
                course_data = await self.extract_from_page_content()
            
            # Method 3: Try to navigate to specific course pages
            if not course_data:
                course_data = await self.extract_from_navigation()
            
            logger.info(f"Total courses extracted: {len(course_data)}")
            
            # Save results
            with open(OUTPUT_FILENAME, "w") as f:
                json.dump(course_data, f, indent=2)
            logger.info(f"Results saved to {OUTPUT_FILENAME}")
            
            return course_data
            
        except Exception as e:
            logger.error(f"Course scraping failed: {e}")
            await self.page.screenshot(path="scraping_error.png")
            return []

    async def extract_course_cards(self) -> List[Dict]:
        """Extract course information from course cards."""
        course_data = []
        
        # Course card selectors
        course_card_selectors = [
            'div[data-cy="course-card"]',
            '[class*="course-card"]',
            '[class*="course"]',
            '[class*="track"]',
            'div[class*="card"]',
            'a[href*="course"]',
            '[data-testid*="course"]'
        ]
        
        for selector in course_card_selectors:
            try:
                elements = await self.page.query_selector_all(selector)
                if elements:
                    logger.info(f"Found {len(elements)} course elements with selector: {selector}")
                    
                    for i, element in enumerate(elements):
                        try:
                            course_info = await self.extract_course_info_from_element(element)
                            if course_info:
                                course_info['card_index'] = i
                                course_info['extraction_method'] = 'course_card'
                                course_data.append(course_info)
                        except Exception as e:
                            logger.warning(f"Error processing course card {i+1}: {e}")
                            continue
                    
                    if course_data:
                        break
            except Exception as e:
                logger.debug(f"Selector {selector} failed: {e}")
                continue
        
        return course_data

    async def extract_from_page_content(self) -> List[Dict]:
        """Extract course information from page content."""
        course_data = []
        
        try:
            # Get page content
            page_content = await self.page.content()
            
            # Known courses
            known_courses = [
                {"code": "SE101", "name": "Tech Foundations"},
                {"code": "DS101", "name": "Data Science"},
                {"code": "WD101", "name": "Web Development"},
                {"code": "BA101", "name": "Business Analytics"}
            ]
            
            for course in known_courses:
                # Look for course in page content
                course_pattern = f"{course['code']}[^\\n]*?{course['name']}"
                if re.search(course_pattern, page_content, re.IGNORECASE):
                    # Look for progress information
                    progress_pattern = f"{course['code']}[^\\n]*?(\\d+)%[^\\n]*?(\\d+)/(\\d+)\\s*Units?"
                    progress_match = re.search(progress_pattern, page_content, re.IGNORECASE)
                    
                    progress_percentage = 0
                    completed_units = 0
                    total_units = 6
                    
                    if progress_match:
                        progress_percentage = int(progress_match.group(1))
                        completed_units = int(progress_match.group(2))
                        total_units = int(progress_match.group(3))
                        raw_text = progress_match.group(0)
                    else:
                        raw_text = "Progress not found"
                    
                    course_info = {
                        'course_name': f"{course['code']} {course['name']}",
                        'progress_percentage': progress_percentage,
                        'completed_units': completed_units,
                        'total_units': total_units,
                        'course_url': f"https://app.masterschool.com/campus/learn/{course['code'].lower()}",
                        'raw_progress_text': raw_text,
                        'extraction_method': 'page_content'
                    }
                    
                    course_data.append(course_info)
                    logger.info(f"Found course in page content: {course['code']} - {progress_percentage}%")
            
        except Exception as e:
            logger.error(f"Error extracting from page content: {e}")
        
        return course_data

    async def extract_from_navigation(self) -> List[Dict]:
        """Extract course information by navigating to course pages."""
        course_data = []
        
        # Known courses
        known_courses = [
            {"code": "SE101", "name": "Tech Foundations"},
            {"code": "DS101", "name": "Data Science"},
            {"code": "WD101", "name": "Web Development"},
            {"code": "BA101", "name": "Business Analytics"}
        ]
        
        for course in known_courses:
            try:
                logger.info(f"Checking course: {course['code']}")
                
                # Try to navigate to course page
                course_url = f"https://app.masterschool.com/campus/learn/{course['code'].lower()}"
                
                await self.page.goto(course_url, wait_until='domcontentloaded', timeout=30000)
                await asyncio.sleep(3)
                
                current_url = self.page.url
                
                # Check if course exists
                if course['code'].lower() in current_url.lower():
                    course_info = {
                        'course_name': f"{course['code']} {course['name']}",
                        'progress_percentage': 0,
                        'completed_units': 0,
                        'total_units': 6,
                        'course_url': current_url,
                        'raw_progress_text': "Course page accessed",
                        'extraction_method': 'navigation'
                    }
                    
                    # Try to find progress information
                    progress_elements = await self.page.query_selector_all('[class*="progress"], [class*="percentage"], [class*="completion"]')
                    
                    for element in progress_elements:
                        try:
                            text = await element.text_content()
                            if text and '%' in text:
                                # Extract percentage
                                percentage_match = re.search(r'(\d+)%', text)
                                if percentage_match:
                                    course_info['progress_percentage'] = int(percentage_match.group(1))
                                    
                                    # Try to extract units
                                    units_match = re.search(r'(\d+)/(\d+)\s*Units?', text)
                                    if units_match:
                                        course_info['completed_units'] = int(units_match.group(1))
                                        course_info['total_units'] = int(units_match.group(2))
                                    else:
                                        # Calculate units from percentage
                                        course_info['completed_units'] = int((course_info['progress_percentage'] / 100) * 6)
                                    
                                    course_info['raw_progress_text'] = text.strip()
                                    break
                        except:
                            continue
                    
                    course_data.append(course_info)
                    logger.info(f"Course found: {course['code']} - {course_info['progress_percentage']}%")
                else:
                    logger.info(f"Course {course['code']} not found or not accessible")
                
            except Exception as e:
                logger.warning(f"Error checking course {course['code']}: {e}")
                continue
        
        return course_data

    async def extract_course_info_from_element(self, element: ElementHandle) -> Optional[Dict]:
        """Extract course information from a single element."""
        try:
            # Course name
            course_name_selectors = ['h1', 'h2', 'h3', 'h4', '[class*="title"]', '[class*="name"]', 'a']
            course_name = "Unknown Course"
            
            for selector in course_name_selectors:
                try:
                    name_element = await element.query_selector(selector)
                    if name_element:
                        text = await name_element.text_content()
                        if text and len(text.strip()) > 3:
                            course_name = text.strip()
                            break
                except:
                    continue
            
            # Progress information
            progress_text = "0% (0/0 Units)"
            progress_percentage = 0
            completed_units = 0
            total_units = 0
            
            progress_selectors = [
                '[class*="progress"]',
                '[class*="percentage"]',
                '[class*="completion"]',
                'span:has-text("%")',
                'div:has-text("Units")'
            ]
            
            for selector in progress_selectors:
                try:
                    progress_element = await element.query_selector(selector)
                    if progress_element:
                        text = await progress_element.text_content()
                        if text and ('%' in text or 'Unit' in text):
                            progress_text = text.strip()
                            
                            # Parse progress
                            progress_patterns = [
                                r'(\d+)%\s*\((\d+)/(\d+)\s*Units?\)',
                                r'(\d+)%\s*\((\d+)/(\d+)\)',
                                r'(\d+)/(\d+)\s*Units?',
                                r'Unit\s+(\d+)/(\d+)',
                                r'(\d+)%'
                            ]
                            
                            for pattern in progress_patterns:
                                match = re.search(pattern, progress_text, re.IGNORECASE)
                                if match:
                                    if len(match.groups()) == 3:
                                        progress_percentage = int(match.group(1))
                                        completed_units = int(match.group(2))
                                        total_units = int(match.group(3))
                                    elif len(match.groups()) == 2:
                                        completed_units = int(match.group(1))
                                        total_units = int(match.group(2))
                                        progress_percentage = (completed_units / total_units * 100) if total_units > 0 else 0
                                    elif len(match.groups()) == 1:
                                        progress_percentage = int(match.group(1))
                                        completed_units = int((progress_percentage / 100) * 6)
                                        total_units = 6
                                    break
                            
                            break
                except:
                    continue
            
            # Course URL
            course_url = "N/A"
            try:
                link_element = await element.query_selector('a')
                if link_element:
                    href = await link_element.get_attribute('href')
                    if href:
                        course_url = f"https://app.masterschool.com{href}" if not href.startswith('http') else href
            except:
                pass
            
            return {
                'course_name': course_name,
                'progress_percentage': progress_percentage,
                'completed_units': completed_units,
                'total_units': total_units,
                'course_url': course_url,
                'raw_progress_text': progress_text
            }
            
        except Exception as e:
            logger.warning(f"Error extracting course info from element: {e}")
            return None

    async def cleanup(self):
        """Clean up browser resources."""
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if hasattr(self, 'playwright'):
                await self.playwright.stop()
            logger.info("Browser cleanup completed")
        except Exception as e:
            logger.error(f"Cleanup error: {e}")

    async def run(self) -> bool:
        """Run the complete course scraping process."""
        try:
            logger.info("Starting Masterschool Course Scraper V3")
            
            # Initialize browser
            if not await self.initialize_browser():
                return False
            
            # Login
            if not await self.login():
                return False
            
            # Check if we're in demo mode
            if not self.page:  # Demo mode doesn't initialize the page
                return True  # Demo data already saved
            
            # Scrape courses
            courses = await self.scrape_courses_from_dashboard()
            
            if courses:
                logger.info("\n" + "=" * 60)
                logger.info("SCRAPING RESULTS")
                logger.info("=" * 60)
                
                for i, course in enumerate(courses, 1):
                    logger.info(f"\nCourse {i}:")
                    logger.info(f"  Name: {course['course_name']}")
                    logger.info(f"  Progress: {course['progress_percentage']}% ({course['completed_units']}/{course['total_units']} Units)")
                    logger.info(f"  URL: {course['course_url']}")
                    logger.info(f"  Raw Text: {course['raw_progress_text']}")
                    logger.info(f"  Extraction Method: {course.get('extraction_method', 'unknown')}")
                
                logger.info(f"\nTotal courses found: {len(courses)}")
                
                # Summary statistics
                total_progress = sum(c['progress_percentage'] for c in courses)
                avg_progress = total_progress / len(courses) if courses else 0
                
                logger.info(f"Average progress: {avg_progress:.1f}%")
                logger.info(f"Completed courses: {len([c for c in courses if c['progress_percentage'] == 100])}")
                
            else:
                logger.warning("No courses found during scraping")
            
            return True
            
        except Exception as e:
            logger.error(f"Scraper execution failed: {e}")
            return False
        finally:
            await self.cleanup()

async def main():
    """Main execution function."""
    email = os.getenv("MASTERSCHOOL_EMAIL", DEFAULT_EMAIL)
    
    scraper = MasterschoolCourseScraperV3(email)
    success = await scraper.run()
    
    if success:
        print("\nCourse scraping completed successfully!")
        print(f"Check {OUTPUT_FILENAME} for results")
    else:
        print("\nCourse scraping failed. Check logs for details.")

if __name__ == "__main__":
    asyncio.run(main())
