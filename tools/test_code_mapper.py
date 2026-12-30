import json
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.ai.code_mapper import CodeMapper


def test_mapper():
    print("🚀 Testing CodeMapper...")
    mapper = CodeMapper(str(PROJECT_ROOT), enable_cache=False)

    print("🔍 Analyzing directory...")
    code_map = mapper.analyze_directory()

    print("\n📊 Analysis Results:")
    print(f"   Modules found: {len(code_map['modules'])}")

    # Count classes and functions
    total_classes = 0
    total_functions = 0

    for module in code_map["modules"]:
        for child in module.get("children", []):
            if child["type"] == "class":
                total_classes += 1
            elif child["type"] == "function":
                total_functions += 1

    print(f"   Classes found: {total_classes}")
    print(f"   Functions found: {total_functions}")

    # Check for specific key files
    key_files = ["src/ai/supervisor_loop.py", "src/ai/konstrukteur.py"]
    found_files = []
    for module in code_map["modules"]:
        # Normalize paths for comparison
        mod_path = module["name"].replace("\\", "/")
        if any(k in mod_path for k in key_files):
            found_files.append(mod_path)

    print(f"\n✅ Key files found in map: {len(found_files)}/{len(key_files)}")
    for f in found_files:
        print(f"   - {f}")

    if len(code_map["modules"]) > 0:
        print("\n✅ CodeMapper is working correctly.")
    else:
        print("\n❌ CodeMapper failed to find any modules.")


if __name__ == "__main__":
    test_mapper()
