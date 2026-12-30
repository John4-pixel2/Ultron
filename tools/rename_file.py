import os
from pathlib import Path

old_name = Path("tools/share_with_ai_v4..py")
new_name = Path("tools/share_with_ai_v4.py")

if old_name.exists():
    try:
        os.rename(old_name, new_name)
        print(f"✅ Renamed: {old_name} -> {new_name}")
    except Exception as e:
        print(f"❌ Error renaming file: {e}")
else:
    print(f"⚠️ File not found: {old_name}")
