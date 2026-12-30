import asyncio
import logging
import os
import re
from pathlib import Path
from typing import List, Dict, Optional

from playwright.async_api import async_playwright, Page, BrowserContext

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MasterschoolCourseScraper:
    """
    A scraper to extract comprehensive course information from the Masterschool platform.
    This class handles login, navigation, and data extraction for all available courses.
    """

    def __init__(self, login_url: str, dashboard_url: str, email: str):
        self.login_url = login_url
        self.dashboard_url = dashboard_url
        self.email = email
        self.page: Optional[Page] = None
        self.context: Optional[BrowserContext] = None

    async def _robust_goto(self, page: Page, url: str, retries: int = 3, initial_wait_until: str = 'domcontentloaded', timeout: int = 60000) -> bool:
        """
        Attempts to navigate to a URL with retries and dynamic wait conditions.
        """
        for attempt in range(retries):
            logger.info(f"Navigating to {url} (Attempt {attempt + 1}/{retries}) with timeout {timeout / 1000}s")
            try:
                await page.goto(url, wait_until=initial_wait_until, timeout=timeout)
                # Wait for a common element on the login page to ensure it's loaded
                await page.wait_for_selector('button:has-text("Login with email")', timeout=15000)
                logger.info(f"Successfully navigated to {url} and found login button.")
                return True
            except Exception as e:
                logger.warning(f"Navigation to {url} failed on attempt {attempt + 1}: {e}")
                if attempt < retries - 1:
                    await asyncio.sleep(2 * (attempt + 1)) # Exponential backoff
                else:
                    logger.error(f"Failed to navigate to {url} after {retries} attempts.")
                    return False
        return False

    async def login(self) -> bool:
        """
        Performs the login process. Requires manual email verification.
        """
        if not self.page:
            logger.error("Page not initialized. Call start() first.")
            return False

        logger.info("Starting login process...")
        if not await self._robust_goto(self.page, self.login_url):
            return False

        try:
            # Click "Login with email" button
            await self.page.click('button:has-text("Login with email")')
            logger.info("Clicked 'Login with email' button.")
            await asyncio.sleep(2) # Short delay for UI to react

            # Enter email
            await self.page.fill('input[type="email"]', self.email)
            logger.info(f"Entered email: {self.email}")
            await self.page.click('button:has-text("Continue")')
            logger.info("Clicked 'Continue' after entering email.")

            logger.warning("Manual email verification required. Please check your email and verify the login.")
            logger.warning("Waiting for successful login to dashboard...")

            # Wait until the page navigates to the dashboard URL after successful manual verification
            await self.page.wait_for_url(self.dashboard_url, timeout=90000) # Increased timeout for manual step
            logger.info("Successfully logged in and navigated to dashboard.")
            return True
        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False

    async def scrape_all_courses(self) -> List[Dict]:
        """
        Navigates to the dashboard and scrapes details for all available courses.
        """
        if not self.page:
            logger.error("Page not initialized. Call start() first.")
            return []

        logger.info(f"Navigating to course dashboard: {self.dashboard_url}")
        await self.page.goto(self.dashboard_url, wait_until='domcontentloaded')
        await self.page.wait_for_selector('div[data-cy="course-card"]', timeout=30000) # Wait for course cards to load

        course_data: List[Dict] = []
        course_cards = await self.page.query_selector_all('div[data-cy="course-card"]')

        for card in course_cards:
            course_name_element = await card.query_selector('h3')
            course_name = await course_name_element.text_content() if course_name_element else "N/A"

            progress_text_element = await card.query_selector('div[data-cy="course-progress-text"]')
            progress_text = await progress_text_element.text_content() if progress_text_element else "0% (0/0 Units)"

            course_url_element = await card.query_selector('a')
            course_url = await course_url_element.get_attribute('href') if course_url_element else "N/A"

            # Regex to parse progress_text like "80% (4/6 Units)"
            progress_match = re.search(r'(\d+)%\s*\((\d+)/(\d+)\s*Units\)', progress_text)
            progress_percentage = int(progress_match.group(1)) if progress_match else 0
            completed_units = int(progress_match.group(2)) if progress_match else 0
            total_units = int(progress_match.group(3)) if progress_match else 0

            course_data.append({
                "course_name": course_name.strip(),
                "progress_percentage": progress_percentage,
                "completed_units": completed_units,
                "total_units": total_units,
                "course_url": f"https://app.masterschool.com{course_url}" if course_url and not course_url.startswith('http') else course_url,
                "raw_progress_text": progress_text.strip() # For debugging/verification
            })
        logger.info(f"Scraped {len(course_data)} courses.")
        return course_data

    async def start(self):
        """Initializes the browser and context."""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=False) # Set to True for production
        self.context = await self.browser.new_context()
        self.page = await self.context.new_page()

    async def close(self):
        """Closes the browser."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

async def main():
    login_url = "https://app.masterschool.com/campus/auth/login"
    dashboard_url = "https://app.masterschool.com/campus/learn"
    email = os.getenv("MASTERSCHOOL_EMAIL", "johnone@medionmail.com") # Use environment variable for email

    scraper = MasterschoolCourseScraper(login_url, dashboard_url, email)
    await scraper.start()

    try:
        if await scraper.login():
            courses = await scraper.scrape_all_courses()
            if courses:
                logger.info("\n--- Masterschool Course Overview ---")
                for course in courses:
                    logger.info(f"Course: {course['course_name']}")
                    logger.info(f"  Progress: {course['progress_percentage']}% ({course['completed_units']}/{course['total_units']} Units)")
                    logger.info(f"  URL: {course['course_url']}")
                    logger.info(f"  Raw Text: {course['raw_progress_text']}")
                    logger.info("-" * 30)
            else:
                logger.warning("No courses found or scraped.")
        else:
            logger.error("Failed to log in. Cannot scrape courses.")
    finally:
        await scraper.close()

if __name__ == "__main__":
    asyncio.run(main())