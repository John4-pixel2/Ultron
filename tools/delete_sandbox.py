import shutil
from pathlib import Path

sandbox_dir = Path(".sandbox")

if sandbox_dir.exists():
    try:
        shutil.rmtree(sandbox_dir)
        print(f"✅ Deleted directory: {sandbox_dir}")
    except Exception as e:
        print(f"❌ Error deleting directory: {e}")
else:
    print(f"⚠️ Directory not found: {sandbox_dir}")
