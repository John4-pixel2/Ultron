import os
import subprocess
import sys


def setup_environment():
    print("🚀 Setting up test environment...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--upgrade", "setuptools"]
        )
    except subprocess.CalledProcessError:
        print("⚠️  Failed to update setuptools, but continuing anyway...")
    if not os.path.exists(".env"):
        print("📝 Creating .env file from .env.example")
        if os.path.exists(".env.example"):
            with open(".env.example", "r") as src, open(".env", "w") as dst:
                dst.write(src.read())
            print("✅ Created .env file. Please update it with your API keys.")
        else:
            print("⚠️  .env.example not found. Creating a minimal .env file...")
            with open(".env", "w") as f:
                f.write(
                    "# API Keys\nBANK_QWEN_API_KEY=your_qwen_key_here\nOPENROUTER_API_KEY=your_openrouter_key_here\n"
                )
    print("📦 Installing required packages...")
    try:
        subprocess.check_call(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "aiohttp",
                "pytest-mock",
                "pytest-asyncio",
                "python-dotenv",
            ]
        )
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False
    print("\n✨ Setup complete! You can now run tests with:")
    print("   python test_runner.py")
    return True


if __name__ == "__main__":
    setup_environment()
