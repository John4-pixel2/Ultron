#!/usr/bin/env python3
"""
Start Manual Course Completion with V4 Support
Navigate to DS101 Unit 5 and keep browser open for manual completion
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path.cwd()))

from masterschool_automation_engine_v4 import MasterschoolAutomationV4


async def start_manual_completion():
    """Start manual course completion with V4 support"""
    print("🚀 Starting Manual Course Completion with V4 Support")
    print("=" * 60)
    
    automation = MasterschoolAutomationV4()
    
    try:
        # Initialize browser with V4 optimizations
        await automation.initialize_browser()
        print("✅ Browser initialized with V4 stealth mode")
        
        # Navigate to DS101 Unit 5
        print("\n📚 Navigating to DS101 Unit 5: Data Wrangling & Cleaning")
        unit_url = "https://app.masterschool.com/campus/learn/ds101/unit/5"
        await automation.robust_goto(unit_url)
        print("✅ Navigated to DS101 Unit 5")
        
        # Wait for page to load
        await asyncio.sleep(2)
        
        # Show current page info
        current_url = automation.page.url
        page_title = await automation.page.title()
        print(f"\n📍 Current URL: {current_url}")
        print(f"📄 Page Title: {page_title}")
        
        print("\n" + "=" * 60)
        print("💡 Browser is ready for manual course completion")
        print("=" * 60)
        print("\n📋 Instructions:")
        print("1. Complete DS101 Unit 5 content manually")
        print("2. Watch videos, complete quizzes, submit assignments")
        print("3. When done with Unit 5, type 'next' to go to Unit 6")
        print("4. Type 'wd101' to go to WD101 Unit 6")
        print("5. Type 'quit' to exit")
        print("\n💡 V4 Features Active:")
        print("- Stealth Mode (anti-bot evasion)")
        print("- Session Persistence (auto-save)")
        print("- Human-like interactions")
        print("=" * 60)
        
        # Keep browser open for manual completion
        while True:
            command = input("\n🎯 Command (next/wd101/quit): ").strip().lower()
            
            if command == "next":
                # Navigate to DS101 Unit 6
                print("\n📚 Navigating to DS101 Unit 6: Real-world Data Projects")
                unit_url = "https://app.masterschool.com/campus/learn/ds101/unit/6"
                await automation.robust_goto(unit_url)
                print("✅ Navigated to DS101 Unit 6")
                await asyncio.sleep(2)
                current_url = automation.page.url
                page_title = await automation.page.title()
                print(f"📍 Current URL: {current_url}")
                print(f"📄 Page Title: {page_title}")
                
            elif command == "wd101":
                # Navigate to WD101 Unit 6
                print("\n📚 Navigating to WD101 Unit 6: Web Development Portfolio")
                unit_url = "https://app.masterschool.com/campus/learn/wd101/unit/6"
                await automation.robust_goto(unit_url)
                print("✅ Navigated to WD101 Unit 6")
                await asyncio.sleep(2)
                current_url = automation.page.url
                page_title = await automation.page.title()
                print(f"📍 Current URL: {current_url}")
                print(f"📄 Page Title: {page_title}")
                
            elif command == "quit":
                print("\n👋 Saving session and exiting...")
                await automation.save_session()
                await automation.context.close()
                await automation.browser.close()
                await automation.playwright.stop()
                print("✅ Session saved and browser closed")
                break
                
            else:
                print("⚠️ Unknown command. Use: next, wd101, or quit")
        
        return True
        
    except KeyboardInterrupt:
        print("\n👋 Interrupted. Saving session and exiting...")
        await automation.save_session()
        await automation.context.close()
        await automation.browser.close()
        await automation.playwright.stop()
        print("✅ Session saved and browser closed")
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    asyncio.run(start_manual_completion())
