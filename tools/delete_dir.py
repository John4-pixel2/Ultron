import shutil
from pathlib import Path

dir_to_delete = Path("tests/__init__.py")

if dir_to_delete.is_dir():
    try:
        shutil.rmtree(dir_to_delete)
        print(f"✅ Deleted directory: {dir_to_delete}")
    except Exception as e:
        print(f"❌ Error deleting directory: {e}")
elif dir_to_delete.exists():
    print(f"⚠️ Path exists but is not a directory: {dir_to_delete}")
else:
    print(f"⚠️ Directory not found: {dir_to_delete}")
