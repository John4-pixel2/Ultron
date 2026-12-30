import os
from pathlib import Path

file_to_delete = Path("src/ai/working_supervisor.py")

if file_to_delete.exists():
    try:
        os.remove(file_to_delete)
        print(f"✅ Deleted: {file_to_delete}")
    except Exception as e:
        print(f"❌ Error deleting file: {e}")
else:
    print(f"⚠️ File not found: {file_to_delete}")
