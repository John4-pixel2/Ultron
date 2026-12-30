#!/usr/bin/env python3
"""
Masterschool Course Scraper V2 - Enhanced with better login handling
"""

import asyncio
import json
import logging
import os
import re
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

from playwright.async_api import async_playwright, Page, BrowserContext

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MasterschoolCourseScraperV2:
    """
    Enhanced scraper to extract comprehensive course information from the Masterschool platform.
    This version includes better login handling and debugging capabilities.
    """

    def __init__(self, login_url: str, dashboard_url: str, email: str):
        self.login_url = login_url
        self.dashboard_url = dashboard_url
        self.email = email
        self.page: Optional[Page] = None
        self.context: Optional[BrowserContext] = None
        self.browser = None
        self.playwright = None

    async def start(self):
        """Initializes the browser with enhanced settings."""
        logger.info("Starting browser with enhanced settings...")
        
        self.playwright = await async_playwright().start()
        
        # Launch browser with stealth settings
        self.browser = await self.playwright.chromium.launch(
            headless=False,  # Show browser for debugging
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--disable-web-security',
                '--disable-features=VizDisplayCompositor',
                '--disable-gpu',
                '--disable-software-rasterizer'
            ]
        )
        
        # Create context with realistic settings
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='en-US'
        )
        
        # Add stealth scripts
        await self.context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
        """)
        
        self.page = await self.context.new_page()
        
        # Set longer timeout
        self.page.set_default_timeout(60000)
        
        logger.info("Browser initialized successfully")

    async def close(self):
        """Closes the browser."""
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info("Browser closed successfully")
        except Exception as e:
            logger.error(f"Error closing browser: {e}")

    async def take_debug_screenshot(self, name: str):
        """Take a screenshot for debugging."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"debug_{name}_{timestamp}.png"
            await self.page.screenshot(path=filename)
            logger.info(f"Debug screenshot saved: {filename}")
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")

    async def login_with_manual_verification(self) -> bool:
        """
        Performs the login process with manual email verification.
        """
        logger.info("Starting enhanced login process...")
        
        try:
            # Navigate to login page
            logger.info(f"Navigating to: {self.login_url}")
            await self.page.goto(self.login_url, wait_until='networkidle')
            await asyncio.sleep(3)
            
            await self.take_debug_screenshot("login_page_loaded")
            
            # Step 1: Look for email login button
            logger.info("Looking for email login button...")
            
            email_button_selectors = [
                'button:has-text("Login with email")',
                'button:has-text("Continue with email")',
                'button:has-text("Email")',
                '[data-testid*="email"] button',
                'button[class*="email"]',
                'a:has-text("email")'
            ]
            
            button_found = False
            for selector in email_button_selectors:
                try:
                    elements = await self.page.query_selector_all(selector)
                    if elements:
                        logger.info(f"Found {len(elements)} elements with selector: {selector}")
                        for i, element in enumerate(elements):
                            try:
                                text = await element.text_content()
                                logger.info(f"Button {i+1} text: {text}")
                                
                                # Click the button
                                await element.click()
                                logger.info(f"Clicked button with selector: {selector}")
                                button_found = True
                                await asyncio.sleep(3)
                                break
                            except Exception as e:
                                logger.warning(f"Failed to click button {i+1}: {e}")
                                continue
                        
                        if button_found:
                            break
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {e}")
                    continue
            
            if not button_found:
                logger.error("No email login button found")
                await self.take_debug_screenshot("no_email_button")
                return False
            
            await self.take_debug_screenshot("after_email_button_click")
            
            # Step 2: Look for email input
            logger.info("Looking for email input field...")
            
            email_input_selectors = [
                'input[type="email"]',
                'input[placeholder*="email"]',
                'input[name="email"]',
                'input[aria-label*="email"]',
                '[data-testid*="email"] input',
                'input[id*="email"]'
            ]
            
            email_filled = False
            for selector in email_input_selectors:
                try:
                    elements = await self.page.query_selector_all(selector)
                    if elements:
                        logger.info(f"Found {len(elements)} email inputs with selector: {selector}")
                        
                        for element in elements:
                            try:
                                # Check if element is visible and editable
                                is_visible = await element.is_visible()
                                is_enabled = await element.is_enabled()
                                
                                if is_visible and is_enabled:
                                    await element.fill(self.email)
                                    logger.info(f"Filled email: {self.email}")
                                    email_filled = True
                                    await asyncio.sleep(2)
                                    break
                            except Exception as e:
                                logger.warning(f"Failed to fill email input: {e}")
                                continue
                        
                        if email_filled:
                            break
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {e}")
                    continue
            
            if not email_filled:
                logger.error("No email input field found")
                await self.take_debug_screenshot("no_email_input")
                return False
            
            await self.take_debug_screenshot("email_filled")
            
            # Step 3: Look for submit button
            logger.info("Looking for submit button...")
            
            submit_selectors = [
                'button[type="submit"]',
                'button:has-text("Continue")',
                'button:has-text("Next")',
                'button:has-text("Submit")',
                'button:has-text("Send")',
                'button:has-text("Login")',
                '[data-testid*="submit"] button',
                'button[class*="submit"]'
            ]
            
            submit_clicked = False
            for selector in submit_selectors:
                try:
                    elements = await self.page.query_selector_all(selector)
                    if elements:
                        logger.info(f"Found {len(elements)} submit buttons with selector: {selector}")
                        
                        for element in elements:
                            try:
                                text = await element.text_content()
                                logger.info(f"Submit button text: {text}")
                                
                                await element.click()
                                logger.info(f"Clicked submit button: {selector}")
                                submit_clicked = True
                                await asyncio.sleep(3)
                                break
                            except Exception as e:
                                logger.warning(f"Failed to click submit button: {e}")
                                continue
                        
                        if submit_clicked:
                            break
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {e}")
                    continue
            
            if not submit_clicked:
                logger.error("No submit button found")
                await self.take_debug_screenshot("no_submit_button")
                return False
            
            await self.take_debug_screenshot("after_submit")
            
            # Step 4: Wait for manual verification
            logger.info("=" * 60)
            logger.info("MANUAL EMAIL VERIFICATION REQUIRED")
            logger.info("=" * 60)
            logger.info(f"Please check your email: {self.email}")
            logger.info("Look for a Masterschool login email and click the verification link")
            logger.info("The scraper will wait for you to complete this process...")
            logger.info("=" * 60)
            
            # Wait for successful login with extended timeout
            logger.info("Waiting for manual verification and login...")
            
            for i in range(60):  # Wait up to 10 minutes
                try:
                    current_url = self.page.url
                    logger.info(f"Checking login status... ({i+1}/60) - Current URL: {current_url}")
                    
                    # Check if we've successfully logged in
                    success_indicators = [
                        "learn" in current_url and "login" not in current_url,
                        "dashboard" in current_url,
                        "campus/learn" in current_url,
                        "courses" in current_url
                    ]
                    
                    if any(success_indicators):
                        logger.info(f"Successfully logged in! URL: {current_url}")
                        await asyncio.sleep(5)  # Wait for page to fully load
                        await self.take_debug_screenshot("login_successful")
                        return True
                    
                    # Check if we're still on login/verification page
                    if "verify-email" in current_url:
                        logger.info(f"Waiting for email verification... ({i+1}/60)")
                    elif "login" in current_url:
                        logger.info(f"Still on login page... ({i+1}/60)")
                    else:
                        logger.info(f"Redirected to: {current_url}")
                    
                    await asyncio.sleep(10)  # Wait 10 seconds between checks
                    
                except Exception as e:
                    logger.warning(f"Error checking login status: {e}")
                    await asyncio.sleep(10)
            
            logger.error("Login verification timeout")
            await self.take_debug_screenshot("login_timeout")
            
            # Final check - maybe we're logged in despite timeout
            current_url = self.page.url
            if any(indicator in current_url for indicator in ["learn", "dashboard", "campus/learn"]):
                logger.info("Actually logged in despite timeout!")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Login process failed: {e}")
            await self.take_debug_screenshot("login_error")
            return False

    async def scrape_courses_from_dashboard(self) -> List[Dict]:
        """
        Scrape course information from the dashboard.
        """
        logger.info("Starting course scraping from dashboard...")
        
        try:
            # Navigate to learn dashboard if not already there
            current_url = self.page.url
            if "learn" not in current_url:
                logger.info(f"Navigating to dashboard: {self.dashboard_url}")
                await self.page.goto(self.dashboard_url, wait_until='domcontentloaded')
                await asyncio.sleep(5)
            
            await self.take_debug_screenshot("dashboard_loaded")
            
            # Look for course information in multiple ways
            course_data = []
            
            # Method 1: Look for course cards
            course_cards = await self.find_course_cards()
            
            if course_cards:
                logger.info(f"Found {len(course_cards)} course cards")
                course_data = await self.extract_from_course_cards(course_cards)
            
            # Method 2: If no cards found, look for course information in page content
            if not course_data:
                logger.info("No course cards found, searching page content...")
                course_data = await self.extract_from_page_content()
            
            # Method 3: Try to navigate to specific course pages
            if not course_data:
                logger.info("Trying to navigate to course pages...")
                course_data = await self.extract_from_navigation()
            
            logger.info(f"Total courses extracted: {len(course_data)}")
            
            # Save results
            with open("scraped_courses_v2.json", "w") as f:
                json.dump(course_data, f, indent=2)
            logger.info("Results saved to scraped_courses_v2.json")
            
            return course_data
            
        except Exception as e:
            logger.error(f"Course scraping failed: {e}")
            await self.take_debug_screenshot("scraping_error")
            return []

    async def find_course_cards(self):
        """Find course cards using multiple selectors."""
        course_card_selectors = [
            'div[data-cy="course-card"]',
            '[class*="course-card"]',
            '[class*="course"]',
            '[class*="track"]',
            'div[class*="card"]',
            'a[href*="course"]',
            '[data-testid*="course"]',
            '[class*="learning-path"]',
            '[class*="program"]'
        ]
        
        for selector in course_card_selectors:
            try:
                elements = await self.page.query_selector_all(selector)
                if elements:
                    logger.info(f"Found {len(elements)} elements with selector: {selector}")
                    return elements
            except Exception as e:
                logger.debug(f"Selector {selector} failed: {e}")
                continue
        
        return []

    async def extract_from_course_cards(self, course_cards):
        """Extract course information from course cards."""
        course_data = []
        
        for i, card in enumerate(course_cards):
            try:
                logger.info(f"Processing course card {i+1}/{len(course_cards)}")
                
                course_info = await self.extract_course_info_from_element(card)
                if course_info:
                    course_info['card_index'] = i
                    course_data.append(course_info)
                    
            except Exception as e:
                logger.warning(f"Error processing course card {i+1}: {e}")
                continue
        
        return course_data

    async def extract_from_page_content(self):
        """Extract course information from page content."""
        course_data = []
        
        try:
            # Get page content
            page_content = await self.page.content()
            
            # Look for course patterns
            course_patterns = [
                r'(SE101|DS101|WD101|BA101).*?(Tech Foundations|Data Science|Web Development|Business Analytics)',
                r'Unit\s+(\d+)/(\d+)',
                r'(\d+)%\s*\((\d+)/(\d+)\s*Units?\)',
                r'progress.*?(\d+)%'
            ]
            
            # Extract course information using regex
            found_courses = []
            
            # Look for course codes and names
            course_code_pattern = r'(SE101|DS101|WD101|BA101)[^\n]*?(Tech Foundations|Data Science|Web Development|Business Analytics)'
            course_matches = re.findall(course_code_pattern, page_content, re.IGNORECASE)
            
            for code, name in course_matches:
                course_info = {
                    'course_name': f"{code} {name}",
                    'progress_percentage': 0,
                    'completed_units': 0,
                    'total_units': 6,  # Default
                    'course_url': f"https://app.masterschool.com/campus/learn/{code.lower()}",
                    'raw_progress_text': "Unknown",
                    'extraction_method': "page_content"
                }
                found_courses.append(course_info)
            
            # Try to find progress information for each course
            for course in found_courses:
                course_code = course['course_name'].split()[0]
                
                # Look for progress patterns near the course code
                progress_pattern = f"{course_code}[^\\n]*?(\\d+)%[^\\n]*?(\\d+)/(\\d+)\\s*Units?"
                progress_match = re.search(progress_pattern, page_content, re.IGNORECASE)
                
                if progress_match:
                    course['progress_percentage'] = int(progress_match.group(1))
                    course['completed_units'] = int(progress_match.group(2))
                    course['total_units'] = int(progress_match.group(3))
                    course['raw_progress_text'] = progress_match.group(0)
            
            course_data.extend(found_courses)
            
        except Exception as e:
            logger.error(f"Error extracting from page content: {e}")
        
        return course_data

    async def extract_from_navigation(self):
        """Extract course information by navigating to course pages."""
        course_data = []
        
        # Known course codes
        courses = [
            {"code": "SE101", "name": "Tech Foundations"},
            {"code": "DS101", "name": "Data Science"},
            {"code": "WD101", "name": "Web Development"},
            {"code": "BA101", "name": "Business Analytics"}
        ]
        
        for course in courses:
            try:
                logger.info(f"Checking course: {course['code']}")
                
                # Try to navigate to course page
                course_url = f"https://app.masterschool.com/campus/learn/{course['code'].lower()}"
                
                await self.page.goto(course_url, wait_until='domcontentloaded')
                await asyncio.sleep(3)
                
                current_url = self.page.url
                
                # Check if course exists
                if course['code'].lower() in current_url.lower():
                    # Extract course information
                    course_info = {
                        'course_name': f"{course['code']} {course['name']}",
                        'progress_percentage': 0,
                        'completed_units': 0,
                        'total_units': 6,
                        'course_url': current_url,
                        'raw_progress_text': "Visited course page",
                        'extraction_method': "navigation"
                    }
                    
                    # Try to find progress information on the page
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

    async def extract_course_info_from_element(self, element):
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
            progress_selectors = [
                '[class*="progress"]',
                '[class*="percentage"]',
                '[class*="completion"]',
                'span:has-text("%")',
                'div:has-text("Units")'
            ]
            
            progress_text = "0% (0/0 Units)"
            progress_percentage = 0
            completed_units = 0
            total_units = 0
            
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
                                        completed_units = int((progress_percentage / 100) * 6)  # Assume 6 units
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
                'raw_progress_text': progress_text,
                'extraction_method': "course_card"
            }
            
        except Exception as e:
            logger.warning(f"Error extracting course info from element: {e}")
            return None

async def main():
    """Main execution function."""
    login_url = "https://app.masterschool.com/campus/auth/login"
    dashboard_url = "https://app.masterschool.com/campus/learn"
    email = os.getenv("MASTERSCHOOL_EMAIL", "johnone@medionmail.com")
    
    logger.info("Starting Masterschool Course Scraper V2")
    logger.info(f"Email: {email}")
    
    scraper = MasterschoolCourseScraperV2(login_url, dashboard_url, email)
    
    try:
        await scraper.start()
        
        # Login with manual verification
        if await scraper.login_with_manual_verification():
            logger.info("Login successful, starting course scraping...")
            
            # Scrape courses
            courses = await scraper.scrape_courses_from_dashboard()
            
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
        else:
            logger.error("Login failed, cannot scrape courses")
            
    except Exception as e:
        logger.error(f"Scraper execution failed: {e}")
    finally:
        await scraper.close()

if __name__ == "__main__":
    asyncio.run(main())
