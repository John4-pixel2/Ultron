# test_harvester_simple.py (Run inside venv_ai_core)
import json
from datetime import datetime

class SimpleHarvester:
    def __init__(self):
        self.logs = []
    
    def capture(self, task, result, confidence):
        entry = {
            "time": datetime.now().isoformat(),
            "task": task,
            "result": result,
            "confidence": confidence,
            "learnable": confidence > 0.8  # Only learn from high confidence
        }
        self.logs.append(entry)
        print(f"✅ Captured: {task} (Confidence: {confidence})")
        if entry['learnable']:
            print("🎓 Marked for Training!")
        return entry

# Simulate an AI Agent interaction
harvester = SimpleHarvester()

# Scenario 1: High Confidence Success (Should Learn)
harvester.capture("UX_Check_Button_Color", "Green is good", 0.95)

# Scenario 2: Low Confidence Guess (Should NOT Learn yet)
harvester.capture("Complex_Refactor_Plan", "Maybe split file?", 0.45)

# Save to "Memory"
with open("memory/harvest_test.json", "w") as f:
    json.dump(harvester.logs, f, indent=2)

print("\n🚀 Test Complete! Check memory/harvest_test.json")
