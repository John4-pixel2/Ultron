import os
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "aqual_wisdom.sqlite"
if DB_PATH.exists():
    try:
        os.remove(DB_PATH)
        print(f"Deleted {DB_PATH}")
    except Exception as e:
        print(f"Error deleting DB: {e}")
else:
    print("DB does not exist.")
