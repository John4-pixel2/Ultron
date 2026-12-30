import os
from pathlib import Path

from dotenv import load_dotenv

# Calculate paths
FILE_PATH = Path(__file__).resolve()
PROJECT_ROOT = FILE_PATH.parent.parent
ENV_PATH = PROJECT_ROOT / ".env"

print(f"📂 Project Root: {PROJECT_ROOT}")
print(f"📄 Env Path: {ENV_PATH}")
print(f"❓ Env Exists: {ENV_PATH.exists()}")

if ENV_PATH.exists():
    print(f"📖 Reading .env content (first 5 lines):")
    with open(ENV_PATH, "r") as f:
        for i, line in enumerate(f):
            if i < 5:
                print(f"   {line.strip()}")

print("\n🔄 Loading .env...")
load_dotenv(ENV_PATH, override=True)

print("\n🔑 Checking Keys:")
groq_key = os.getenv("GROQ_API_KEY")
if groq_key:
    print(
        f"✅ GROQ_API_KEY found: {groq_key[:5]}...{groq_key[-4:]} (Length: {len(groq_key)})"
    )
else:
    print("❌ GROQ_API_KEY NOT found in os.environ")

# Check for other keys
qwen_key = os.getenv("QWEN_API_KEY")
if qwen_key:
    print(f"✅ QWEN_API_KEY found")
else:
    print("❌ QWEN_API_KEY NOT found")
