from sommelier_with_harvester import SommelierWithHarvester
import json

s = SommelierWithHarvester()

# Test cases designed to hit different confidence levels
tests = [
    ("button", "green submit button", {"page": "checkout"}),
    ("button", "red delete button", {"page": "settings"}),
    ("button", "blue primary CTA", {"page": "landing"}),
    ("header", "huge logo with no text", {"page": "home"})
]

for element, description, context in tests:
    result = s.analyze_ui_element(element, description, context)
    s.save_harvest_log()
    print(f"✅ {element}: confidence {result.get('confidence', 0.0)} → learnable: {result.get('confidence', 0) > 0.8}")
