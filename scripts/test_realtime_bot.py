#!/usr/bin/env python3
"""
🧪 Test Real-Time Learning Bot
"""

import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_realtime_bot():
    print("🧪 Testing Real-Time Learning Bot")
    
    try:
        from bots.realtime_learning_bot import RealTimeLearningBot
        print("✅ Real-Time Bot imports successful")
        
        # Test pattern learning
        bot = RealTimeLearningBot.__new__(RealTimeLearningBot)
        bot.learning_patterns = {}
        bot.interaction_log = []
        bot.learning_patterns["test"] = 5
        bot.learning_patterns["learning"] = 3
        
        progress = bot._calculate_learning_progress()
        print(f"✅ Learning progress: {progress:.1f}%")
        
        # Test intent extraction
        intent = bot._extract_intent("How well does system handle requests?")
        print(f"✅ Intent extraction: {intent}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_realtime_bot()
    print(f"Result: {'✅ READY' if success else '❌ ISSUES'}")
