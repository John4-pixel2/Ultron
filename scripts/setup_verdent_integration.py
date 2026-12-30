#!/usr/bin/env python3
"""
🚀 Verdent AI Integration Setup
Automated setup script for Verdent AI integration with your existing system
"""

import os
import sys
import subprocess
import json
from pathlib import Path
from typing import Dict, Any, List

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

def run_command(cmd: List[str], description: str) -> bool:
    """Run a command and return success status"""
    print(f"🔧 {description}...")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(f"   Output: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed")
        print(f"   Error: {e.stderr}")
        return False

def check_prerequisites() -> bool:
    """Check if prerequisites are installed"""
    print("🔍 Checking prerequisites...")
    
    prerequisites = [
        ("node", "--version", "Node.js"),
        ("npm", "--version", "npm"),
        ("python3", "--version", "Python 3"),
        ("npx", "--version", "npx")
    ]
    
    all_good = True
    for cmd, version_arg, name in prerequisites:
        try:
            subprocess.run([cmd, version_arg], capture_output=True, check=True)
            print(f"✅ {name} is available")
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"❌ {name} is not available")
            all_good = False
    
    return all_good

def setup_verdent_dependencies() -> bool:
    """Install Verdent AI dependencies"""
    print("\n📦 Installing Verdent dependencies...")
    
    # Install dependencies
    return run_command(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
        "Installing Python dependencies"
    )

def create_environment_config() -> bool:
    """Create environment configuration"""
    print("\n⚙️  Creating environment configuration...")
    
    env_file = PROJECT_ROOT / ".env.verdent"
    
    config = {
        "VERDANT_API_KEY": "your_verdent_api_key_here",
        "VERDANT_WORKSPACE_ID": "your_workspace_id_here", 
        "VERDANT_BASE_URL": "http://localhost:3000/api",
        "OLLAMA_HOST": "localhost:11434",
        "OLLAMA_MODEL": "phi3:mini",
        "DB_USER": "sommelier",
        "DB_PASSWORD": "your_password",
        "DB_NAME": "master_sommelier_db",
        "GITHUB_TOKEN": "your_github_token_here",
        "FIREBASE_PROJECT_ID": "your_firebase_project_id",
        "SEARCH_ENGINE": "duckduckgo"
    }
    
    try:
        with open(env_file, 'w') as f:
            f.write("# Verdent AI Configuration\n")
            for key, value in config.items():
                f.write(f"{key}={value}\n")
        
        print(f"✅ Created environment configuration: {env_file}")
        print("⚠️  Please update values in .env.verdent with your actual API keys")
        return True
    except Exception as e:
        print(f"❌ Failed to create environment config: {e}")
        return False

def create_startup_script() -> bool:
    """Create startup script for Verdent services"""
    print("\n🚀 Creating startup script...")
    
    startup_script = PROJECT_ROOT / "start_verdent_services.sh"
    
    script_content = """#!/bin/bash
# 🚀 Verdent AI Services Startup Script

echo "Starting Verdent AI Services..."

# Start Ollama if not running
if ! curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "Starting Ollama..."
    ollama serve &
    sleep 5
fi

# Start Verdent Gateway API
echo "Starting Verdent Gateway API..."
cd /Users/johannesschreiber/PycharmProjects/PythonProject10
python3 -m services.verdant_microservices &

echo "✅ Verdent services started!"
echo "🌐 Verdent API: http://localhost:8001"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for interrupt
trap 'echo "Stopping services..."; pkill -f "verdant_microservices"; exit' INT
wait
"""
    
    try:
        with open(startup_script, 'w') as f:
            f.write(script_content)
        
        # Make executable
        os.chmod(startup_script, 0o755)
        
        print(f"✅ Created startup script: {startup_script}")
        return True
    except Exception as e:
        print(f"❌ Failed to create startup script: {e}")
        return False

def run_integration_tests() -> bool:
    """Run basic integration tests"""
    print("\n🧪 Running integration tests...")
    
    test_script = PROJECT_ROOT / "test_verdent_integration.py"
    
    test_content = """#!/usr/bin/env python3
import asyncio
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

async def test_verdent_integration():
    \"\"\"Test basic Verdent integration\"\"\"
    try:
        # Test imports
        from services.verdant_gateway import VerdentGateway, AgentType, VerdentTask
        from config.verdant_mcp_config import VERDANT_MCP_CONFIG
        
        print("✅ All imports successful")
        
        # Test configuration
        config = {
            "base_url": "http://localhost:3000/api",
            "api_key": "test_key",
            "workspace_id": "test_workspace",
            "mcp_servers": VERDANT_MCP_CONFIG["mcpServers"]
        }
        
        gateway = VerdentGateway(config)
        print("✅ Verdent Gateway initialization successful")
        
        # Test task creation
        task = VerdentTask(
            task_id="test_task",
            agent_type=AgentType.FRONTEND,
            description="Test task",
            context={}
        )
        print("✅ Task creation successful")
        
        print("🎉 All integration tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_verdent_integration())
    sys.exit(0 if success else 1)
"""
    
    try:
        with open(test_script, 'w') as f:
            f.write(test_content)
        
        return run_command(
            [sys.executable, str(test_script)],
            "Running integration tests"
        )
    except Exception as e:
        print(f"❌ Failed to run integration tests: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Verdent AI Integration Setup")
    print("=" * 50)
    
    # Check prerequisites
    if not check_prerequisites():
        print("\n❌ Prerequisites not met. Please install missing tools and try again.")
        return False
    
    # Setup steps
    steps = [
        ("Verdent Dependencies", setup_verdent_dependencies),
        ("Environment Config", create_environment_config),
        ("Startup Script", create_startup_script),
        ("Integration Tests", run_integration_tests)
    ]
    
    success_count = 0
    for step_name, step_func in steps:
        print(f"\n{'='*20} {step_name} {'='*20}")
        if step_func():
            success_count += 1
        else:
            print(f"⚠️  {step_name} failed - continuing with setup...")
    
    # Summary
    print(f"\n{'='*50}")
    print(f"📊 Setup Summary: {success_count}/{len(steps)} steps completed")
    
    if success_count == len(steps):
        print("🎉 Verdent AI integration setup completed successfully!")
        print("\n📋 Next Steps:")
        print("1. Update .env.verdent with your actual API keys")
        print("2. Run: ./start_verdent_services.sh")
        print("3. Visit: http://localhost:8001/docs for API documentation")
        print("4. Test with: curl http://localhost:8001/api/v1/verdant/swarm")
    else:
        print("⚠️  Setup completed with some issues. Please check the logs above.")
    
    return success_count == len(steps)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
