#!/usr/bin/env python3
"""
Quick script to run the Masterschool scraper in demo mode
"""

import asyncio
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from automation.masterschool_course_scraper_v3 import MasterschoolCourseScraperV3

async def run_demo():
    """Run the scraper in demo mode."""
    email = os.getenv("MASTERSCHOOL_EMAIL", "johnone@medionmail.com")
    
    scraper = MasterschoolCourseScraperV3(email)
    
    # Initialize browser
    if not await scraper.initialize_browser():
        print("Failed to initialize browser")
        return False
    
    # Run demo mode directly
    success = await scraper.run_demo_mode()
    
    if success:
        print("\nDemo mode completed successfully!")
        print("Check scraped_courses_v3.json for results")
    else:
        print("\nDemo mode failed")
    
    await scraper.cleanup()
    return success

if __name__ == "__main__":
    asyncio.run(run_demo())
