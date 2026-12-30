#!/usr/bin/env python3
"""
🔧 Verdent MCP Server Configuration
Model Context Protocol servers for Verdent AI integration
"""

import os
from pathlib import Path
from typing import Dict, Any

# Get project root
PROJECT_ROOT = Path(__file__).parent.parent

VERDANT_MCP_CONFIG = {
    "mcpServers": {
        # Local LLM Integration
        "ollama-local": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-ollama",
                "--model", "phi3:mini",
                "--base-url", "http://localhost:11434"
            ],
            "env": {
                "OLLAMA_HOST": "localhost:11434"
            }
        },
        
        # PostgreSQL for Knowledge Base (using your existing setup)
        "postgres-kb": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-postgres",
                "postgresql://localhost:5432/master_sommelier_db"
            ],
            "env": {
                "PGUSER": os.getenv("DB_USER", "sommelier"),
                "PGPASSWORD": os.getenv("DB_PASSWORD", "your_password"),
                "PGDATABASE": os.getenv("DB_NAME", "master_sommelier_db"),
                "PGHOST": "localhost",
                "PGPORT": "5432"
            }
        },
        
        # File System Access (your project directory)
        "filesystem": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-filesystem",
                str(PROJECT_ROOT)
            ],
            "env": {
                "ALLOWED_DIRECTORIES": str(PROJECT_ROOT)
            }
        },
        
        # GitHub Integration
        "github": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-github"
            ],
            "env": {
                "GITHUB_TOKEN": os.getenv("GITHUB_TOKEN", ""),
                "GITHUB_API_URL": "https://api.github.com"
            }
        },
        
        # Firebase Integration (if you have Firebase configured)
        "firebase-rtb": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-firebase",
                "--project", os.getenv("FIREBASE_PROJECT_ID", "your-project-id")
            ],
            "env": {
                "FIREBASE_CREDENTIALS": os.getenv("FIREBASE_CREDENTIALS_PATH", ""),
                "FIREBASE_PROJECT_ID": os.getenv("FIREBASE_PROJECT_ID", "")
            }
        },
        
        # Memory Server (for persistent agent memory)
        "memory-server": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-memory",
                "--storage-path", str(PROJECT_ROOT / "data" / "verdant_memory")
            ],
            "env": {
                "MEMORY_STORAGE_TYPE": "file",
                "MEMORY_MAX_SIZE": "100MB"
            }
        },
        
        # Web Search Server (for research capabilities)
        "web-search": {
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-web-search"
            ],
            "env": {
                "SEARCH_ENGINE": os.getenv("SEARCH_ENGINE", "duckduckgo"),
                "SEARCH_API_KEY": os.getenv("SEARCH_API_KEY", "")
            }
        }
    }
}

# Environment-specific configurations
def get_mcp_config_for_environment(env: str = "development") -> Dict[str, Any]:
    """Get MCP configuration for specific environment"""
    
    if env == "production":
        # Production-specific overrides
        config = VERDANT_MCP_CONFIG.copy()
        
        # Use production database
        config["mcpServers"]["postgres-kb"]["args"] = [
            "-y",
            "@modelcontextprotocol/server-postgres",
            os.getenv("PROD_DB_URL", "postgresql://prod-host:5432/prod_db")
        ]
        
        # Enhanced security for filesystem access
        config["mcpServers"]["filesystem"]["env"]["ALLOWED_DIRECTORIES"] = "/app/readonly"
        
        return config
    
    elif env == "staging":
        # Staging-specific overrides
        config = VERDANT_MCP_CONFIG.copy()
        
        # Use staging database
        config["mcpServers"]["postgres-kb"]["args"] = [
            "-y",
            "@modelcontextprotocol/server-postgres",
            os.getenv("STAGING_DB_URL", "postgresql://staging-host:5432/staging_db")
        ]
        
        return config
    
    else:
        # Development configuration (default)
        return VERDANT_MCP_CONFIG

# Validation functions
def validate_mcp_config(config: Dict[str, Any]) -> List[str]:
    """Validate MCP configuration and return list of issues"""
    issues = []
    
    for server_name, server_config in config.get("mcpServers", {}).items():
        # Check required fields
        if "command" not in server_config:
            issues.append(f"Server {server_name}: missing 'command' field")
        
        if "args" not in server_config:
            issues.append(f"Server {server_name}: missing 'args' field")
        
        # Check environment variables
        env_vars = server_config.get("env", {})
        for env_var, value in env_vars.items():
            if not value and env_var.endswith("_TOKEN") or env_var.endswith("_PASSWORD"):
                issues.append(f"Server {server_name}: environment variable {env_var} is empty")
    
    return issues

# Setup helper functions
def setup_mcp_servers():
    """Setup MCP servers for Verdent integration"""
    
    print("🔧 Setting up MCP servers for Verdent AI...")
    
    # Validate configuration
    config = get_mcp_config_for_environment()
    issues = validate_mcp_config(config)
    
    if issues:
        print("⚠️  Configuration issues found:")
        for issue in issues:
            print(f"   - {issue}")
    else:
        print("✅ MCP configuration is valid")
    
    # Check if required tools are available
    import subprocess
    try:
        # Check if npx is available
        subprocess.run(["npx", "--version"], capture_output=True, check=True)
        print("✅ npx is available")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ npx is not available. Please install Node.js and npm")
        return False
    
    # Check Ollama if configured
    if "ollama-local" in config.get("mcpServers", {}):
        try:
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                print("✅ Ollama is running")
            else:
                print("⚠️  Ollama is not responding properly")
        except:
            print("⚠️  Ollama is not running. Local LLM features will be limited")
    
    print("🚀 MCP servers setup complete!")
    return True

if __name__ == "__main__":
    setup_mcp_servers()
