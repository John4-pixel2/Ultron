#!/usr/bin/env python3
"""
🧪 Local Bot Tester - Test Telegram bot without network
Simulates Telegram messages locally for development
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pathlib import Path
from datetime import datetime
import asyncio
import json

# Mock Telegram classes for local testing
class MockUpdate:
    def __init__(self, text, user_id=12345, username="testuser"):
        self.message = MockMessage(text, user_id, username)
        self.effective_user = MockUser(user_id, username)
        
class MockMessage:
    def __init__(self, text, user_id, username):
        self.text = text
        self.from_user = MockUser(user_id, username)
        
    async def reply_text(self, text, **kwargs):
        print(f"\n🤖 BOT RESPONSE:\n{text}\n")
        return MockMessage("response", 0, "bot")

class MockUser:
    def __init__(self, user_id, username):
        self.id = user_id
        self.username = username
        self.first_name = username

class MockContext:
    def __init__(self):
        self.user_data = {}
        self.args = []
        
class LocalBotTester:
    """Test bot locally without Telegram API"""
    
    def __init__(self):
        self.user_id = 12345
        self.context = MockContext()
        print("🧪 Local Bot Tester initialized")
        print("="*60)
        
    async def test_command(self, command_text):
        """Test a single command"""
        print(f"\n👤 USER: {command_text}")
        
        update = MockUpdate(command_text, self.user_id)
        
        # Parse command
        if command_text.startswith('/'):
            parts = command_text[1:].split()
            cmd = parts[0]
            self.context.args = parts[1:]
            
            print(f"   Command: /{cmd}")
            print(f"   Args: {self.context.args}")
        else:
            print(f"   General message")
            
        # Here you would call your actual bot handlers
        # For now, just echo responses
        
        if command_text.startswith('/start'):
            await self._send_welcome(update)
        elif command_text.startswith('/help'):
            await self._send_help(update)
        elif command_text.startswith('/level'):
            await self._send_level(update)
        elif command_text.startswith('/progress'):
            await self._send_progress(update)
        else:
            await update.message.reply_text(f"Received: {command_text}")
            
    async def _send_welcome(self, update):
        welcome = """🍷 **Welcome to Master Sommelier AI**

🎯 **Mission**: Build measurable AI learning systems

💡 **Core Values**: evidence-based, bootstrap-first, universal standards

👥 **What We Do**: Bootstrap Simulation, Universal Assessment

🤖 **Quick Start**:
• `/help` - Show all commands with examples
• `/level` - Your leadership level
• `/progress` - XP & badges

✅ **Ready to help!** What would you like to know?"""
        await update.message.reply_text(welcome)
        
    async def _send_help(self, update):
        help_text = """🍷 **Master Sommelier AI** — Commands:

🎯 **LEADERSHIP** (John Maxwell 5 Levels)
• `/level` — Show your current level
• `/progress` — XP Dashboard
• `/challenge` — Daily challenge
• `/leaderboard` — Rankings

🤖 **Agents**
• `/ask [Agent] [Question]` - Talk to agents
• `/agents` - List all agents
• `/swarm [Goal]` - Multi-agent mode

📚 **Knowledge**
• `/research [Topic]` - Deep research
• `/library` - Knowledge base
• `/share [URL]` - Save to library

Use any command to test!"""
        await update.message.reply_text(help_text)
        
    async def _send_level(self, update):
        level_text = """🎯 **Your Leadership Level**

📋 **Level 1: Position** 
_Rights given because of job title_

📊 **Progress**: ▓▓░░░░░░░░ 25%
⭐ **XP**: 245
🏆 **Badges**: 3
✅ **Actions Completed**: 5

🚀 **Next: Level 2** 🤝
_The ability to build relationships_

**Benefits:**
• Affiliate links access
• Community features
• Explorer Badge

**Requirements:**
• XP: 500 (You have: 245)
• Share a resource (/share)"""
        await update.message.reply_text(level_text)
        
    async def _send_progress(self, update):
        progress_text = """📈 **Your Progress Dashboard**

🏅 **Level**: 2 | **XP**: 245
📊 **Progress**: ▓▓▓░░░░░░░ 25%
🔥 **Streak**: 3 days
🏆 **Badges**: 3
🎯 **Total Interactions**: 12

**John Maxwell Leadership**: 📋 Position

🎖️ **Recent Badges:**
🔰 Explorer (Bronze)
💡 Contributor (Silver)

⚡ **Most Used Commands:**
• /level: 5 times
• /progress: 3 times

🎯 **Daily Challenge:**
Share one resource with community
💰 Reward: 50 XP

Use `/challenge` for more details!"""
        await update.message.reply_text(progress_text)
        
    async def run_interactive(self):
        """Interactive testing mode"""
        print("\n🧪 INTERACTIVE TEST MODE")
        print("Type commands like /start, /help, /level")
        print("Type 'quit' to exit\n")
        
        while True:
            try:
                user_input = input("👤 > ").strip()
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                if user_input:
                    await self.test_command(user_input)
            except EOFError:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                
        print("\n👋 Tester exited")

async def main():
    tester = LocalBotTester()
    
    # Run some automatic tests first
    print("\n🔄 Running automatic tests...\n")
    
    test_commands = [
        '/start',
        '/help',
        '/level',
        '/progress',
    ]
    
    for cmd in test_commands:
        await tester.test_command(cmd)
        await asyncio.sleep(0.5)
    
    # Then interactive mode
    await tester.run_interactive()

if __name__ == "__main__":
    asyncio.run(main())
