#!/usr/bin/env python3
"""
Navigate to Specific Unit URL and Attempt Completion
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path.cwd()))

from masterschool_automation_engine_v4 import MasterschoolAutomationV4


async def navigate_and_complete():
    """Navigate to specific unit and attempt completion"""
    unit_url = "https://app.masterschool.com/campus/unit/def25985-3ff4-4a45-a0e4-d99405327076.9b7bd5da-ad53-47d4-8d7b-8404aacf591c/sprint/def25985-3ff4-4a45-a0e4-d99405327076.9b7bd5da-ad53-47d4-8d7b-8404aacf591c.3"
    
    print("🎯 Navigating to Specific Unit")
    print("=" * 60)
    print(f"URL: {unit_url[:80]}...")
    print("=" * 60)
    
    automation = MasterschoolAutomationV4()
    
    try:
        # Initialize browser with V4 optimizations
        await automation.initialize_browser()
        print("✅ Browser initialized with V4 stealth mode")
        
        # Navigate to specific unit
        print("\n🔗 Navigating to unit...")
        await automation.robust_goto(unit_url)
        print("✅ Navigated to unit")
        
        # Wait for page to load
        await asyncio.sleep(3)
        
        # Get page info
        current_url = automation.page.url
        page_title = await automation.page.title()
        
        print(f"\n📍 Current URL: {current_url}")
        print(f"📄 Page Title: {page_title}")
        
        # Take screenshot
        screenshot_path = "specific_unit_screenshot.png"
        await automation.page.screenshot(path=screenshot_path)
        print(f"\n📸 Screenshot saved: {screenshot_path}")
        
        # Check for content
        print("\n🔍 Checking for content...")
        
        # Check for videos
        videos = await automation.page.query_selector_all('video, iframe')
        print(f"Videos found: {len(videos)}")
        
        # Check for quizzes
        quizzes = await automation.page.query_selector_all('.quiz, .question, [data-testid*="quiz"]')
        print(f"Quizzes found: {len(quizzes)}")
        
        # Check for assignments
        assignments = await automation.page.query_selector_all('textarea, input[type="file"], [data-testid*="assignment"]')
        print(f"Assignments found: {len(assignments)}")
        
        print("\n💡 Browser is open. Please review the unit content.")
        print("💡 Press Enter to attempt automated completion, or 'quit' to exit...")
        
        command = input().strip().lower()
        
        if command == 'quit':
            print("\n👋 Exiting...")
            await automation.context.close()
            await automation.browser.close()
            await automation.playwright.stop()
            return
        
        # Attempt automated completion
        print("\n🎥 Attempting video watching...")
        await automation.watch_video_with_human_timing()
        
        print("\n📝 Attempting quiz completion...")
        await automation.complete_quiz_with_answers()
        
        print("\n📄 Attempting assignment submission...")
        await automation.submit_assignment(assignment_text="Unit completed via V4 automation")
        
        # Save session
        await automation.save_session()
        print("\n✅ Session saved")
        
        # Keep browser open for review
        print("\n💡 Browser will stay open for review. Press Enter to exit...")
        input()
        
        # Cleanup
        await automation.context.close()
        await automation.browser.close()
        await automation.playwright.stop()
        
        print("\n🎉 Navigation and completion attempt complete!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    asyncio.run(navigate_and_complete())
