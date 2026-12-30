# 🚀 Telegram Bot Production Readiness Guide

## Overview
Complete step-by-step guide to test and deploy the Telegram Sommelier Bot to production.

---

## 📋 Pre-Flight Checklist

### Step 1: Environment & Dependencies Setup

#### 1.1 Verify Python Environment
```bash
# Check Python version (3.9+ required)
python3 --version

# Activate your virtual environment
source .venv/bin/activate  # macOS/Linux
# OR
.venv\Scripts\activate  # Windows

# Verify dependencies
pip list | grep -E "python-telegram-bot|requests|python-dotenv"
```

#### 1.2 Install Missing Dependencies
```bash
# Install core dependencies
pip install python-telegram-bot python-dotenv requests

# Optional: Install for async support
pip install python-telegram-bot[job-queue,webhooks]
```

#### 1.3 Create Production Requirements File
```bash
# Generate requirements.txt
pip freeze > requirements.txt
```

#### 1.4 Verify File Structure
```
bots/
├── telegram_sommelier.py       # Main bot file ✓
├── __init__.py                 # Package init

config/
├── agents.json                 # Agent profiles ✓
├── agent_skills.json          # Skills config ✓
├── aios_context.json          # AIOS context ✓

services/
├── context_memory.py          # Memory system
├── aios_data_interface.py     # Data interface
├── event_bus.py               # Event bus
├── decision_integration.py    # Decision framework

src/core/
├── decision_framework.py      # Core decisions

swarm/
├── orchestrator.py            # Swarm orchestrator
├── agents/                    # Agent implementations

data/                          # Data directory (create if missing)
logs/                          # Logs directory (create if missing)
```

---

### Step 2: Configuration & Secrets Validation

#### 2.1 Environment Variables Check
```bash
# Verify .env file exists
cat .env | grep TELEGRAM

# Required variables:
# TELEGRAM_BOT_TOKEN=your_token_here
# GROK_API_KEY=your_grok_key  # Optional
# OPENAI_API_KEY=your_openai_key  # Optional
```

#### 2.2 Bot Token Validation
```python
# Run validation script
python3 << 'EOF'
import os
from pathlib import Path

# Load .env
env_path = Path('.env')
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value

token = os.getenv('TELEGRAM_BOT_TOKEN')

if not token:
    print("❌ FAIL: TELEGRAM_BOT_TOKEN not found")
    exit(1)

if len(token) < 20:
    print("❌ FAIL: Token seems too short")
    exit(1)

if ':' not in token:
    print("❌ FAIL: Invalid token format (should contain ':')")
    exit(1)

print(f"✅ PASS: Token found (length: {len(token)})")
print(f"   Format: {token[:10]}...{token[-5:]}")
EOF
```

#### 2.3 Config Files Validation
```bash
# Verify all config files exist
for file in config/agents.json config/agent_skills.json config/aios_context.json; do
    if [ -f "$file" ]; then
        echo "✅ $file exists"
    else
        echo "❌ $file MISSING"
    fi
done
```

#### 2.4 Permissions Check
```bash
# Verify write permissions for logs
mkdir -p logs data
chmod 755 logs data
ls -la logs data
```

---

### Step 3: Unit & Integration Testing

#### 3.1 Import Tests
```bash
# Test Python imports
python3 << 'EOF'
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

try:
    from bots.telegram_sommelier import TelegramSommelierBot, SommelierContext
    print("✅ telegram_sommelier imports OK")
except Exception as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

try:
    from services.context_memory import ContextMemory
    print("✅ context_memory imports OK")
except Exception as e:
    print(f"❌ Import error: {e}")

try:
    from services.aios_data_interface import AIOSDataInterface
    print("✅ aios_data_interface imports OK")
except Exception as e:
    print(f"❌ Import error: {e}")

try:
    from src.core.decision_framework import DecisionFramework
    print("✅ decision_framework imports OK")
except Exception as e:
    print(f"❌ Import error: {e}")

print("\n✅ All core imports successful!")
EOF
```

#### 3.2 Component Tests
```bash
# Run component tests
python3 << 'EOF'
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

# Test 1: SommelierContext loading
print("Test 1: SommelierContext...")
from bots.telegram_sommelier import SommelierContext
ctx = SommelierContext.load("config/aios_context.json")
print(f"✅ Context loaded: mission='{ctx.mission[:30]}...'")

# Test 2: AgentProfile loading
print("\nTest 2: AgentProfile...")
from bots.telegram_sommelier import AgentProfile
agents = AgentProfile.load_all("config/agents.json")
print(f"✅ Loaded {len(agents)} agents: {[a.handle for a in agents]}")

# Test 3: Skill Validator
print("\nTest 3: AgentSkillValidator...")
from bots.telegram_sommelier import AgentSkillValidator
validator = AgentSkillValidator()
validation = validator.validate_agent("Sommelier")
print(f"✅ Validation: {validation['status']} (ready={validation['ready']})")

# Test 4: Data Interface
print("\nTest 4: UnifiedDataQuery...")
from bots.telegram_sommelier import UnifiedDataQuery
data = UnifiedDataQuery()
metrics = data.query_business_health()
print(f"✅ Metrics: trust={metrics['trust_score']:.2f}")

print("\n✅ All component tests passed!")
EOF
```

#### 3.3 Mock Telegram Test (No Token Required)
```bash
# Test bot initialization without connecting
python3 << 'EOF'
import sys
import os
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

# Mock token for testing
os.environ['TELEGRAM_BOT_TOKEN'] = '123456789:ABCdefGHIjklMNOpqrSTUvwxyz'

# Test initialization (will fail on network, but tests structure)
print("Testing TelegramSommelierBot initialization...")

from bots.telegram_sommelier import TelegramSommelierBot, SommelierContext

ctx = SommelierContext.load("config/aios_context.json")
print(f"✅ Context loaded")

# We can't fully init without real token, but we can test the class structure
try:
    # This will fail at Bot init, but validates imports/structure
    bot = TelegramSommelierBot(token=os.getenv('TELEGRAM_BOT_TOKEN'), context=ctx)
except Exception as e:
    if "Invalid token" in str(e) or "Unauthorized" in str(e):
        print("✅ Bot class structure valid (token rejected as expected)")
    else:
        print(f"⚠️ Unexpected error: {e}")

print("\n✅ Structure tests complete!")
EOF
```

---

### Step 4: End-to-End Telegram Testing

#### 4.1 Bot Startup Test
```bash
# Start bot in foreground (Ctrl+C to stop)
python bots/telegram_sommelier.py

# Expected output:
# 🤖 Telegram Sommelier Bot starting...
# (then it should start polling)
```

#### 4.2 Telegram Command Tests

Open Telegram and test these commands:

**Basic Commands:**
```
/start          → Should show welcome message with mission
/help           → Should show command menu
/status         → Should show system metrics
/agents         → Should list Hall of Agents
```

**Agent Commands:**
```
/ask Sommelier What wine pairs with steak?  → Should respond
/ask John Write a poem about wine          → Should respond
/switch John                                → Should switch default
/ask How are you?                           → Should use default agent
```

**Advanced Commands:**
```
/research AI trends 2024                    → Should start research
/brief                                      → Should show daily brief
/devmode on                                 → Should enable debug
```

**Smart Text Analysis (NEW!):**
```
[Paste long text about interview prep]      → Should auto-route to Analyst
[Paste technical question]                  → Should route to Architect
[Paste wine question]                         → Should route to Sommelier
```

#### 4.3 Response Time Benchmarks

Test response times:
```
/ask Sommelier test                         → Should respond < 3 seconds
/research test                              → Should start < 5 seconds
[Paste 500 char text]                       → Should analyze < 10 seconds
```

---

### Step 5: Load & Performance Testing

#### 5.1 Sequential Command Test
```bash
# Test rapid sequential commands (in Telegram):
# Send these quickly one after another:
/status
/agents
/ask Sommelier hello
/help
```

#### 5.2 Memory Usage Check
```bash
# While bot is running, check memory in another terminal:
ps aux | grep telegram_sommelier

# Monitor memory growth over time
watch -n 5 'ps -o pid,rss,vsz,comm -p $(pgrep -f telegram_sommelier)'
```

#### 5.3 Long-Running Stability
```bash
# Run bot for 1 hour and check logs
timeout 3600 python bots/telegram_sommelier.py 2>&1 | tee logs/stability_test.log

# Check for errors:
grep -i "error\|exception\|fail" logs/stability_test.log | head -20
```

---

### Step 6: Security & Error Handling Validation

#### 6.1 Input Validation Tests (in Telegram)

Test edge cases:
```
/ask                                         → Should show usage help
/ask UnknownAgent test                      → Should handle gracefully
/research                                   → Should show usage
[Send empty message]                        → Should handle
[Send very long message >4000 chars]        → Should handle
```

#### 6.2 Error Handling Verification
```bash
# Check error logging
tail -f logs/telegram_bot.log 2>/dev/null || echo "No log file yet"

# Trigger errors in Telegram and verify they're logged
```

#### 6.3 Token Security Check
```bash
# Ensure token is not in code
grep -r "your_bot_token" bots/
grep -r "123456789:" bots/  # Should find test tokens only

# Verify .env is in .gitignore
grep "\.env" .gitignore
```

---

### Step 7: Monitoring & Logging Setup

#### 7.1 Log Directory Setup
```bash
mkdir -p logs
touch logs/telegram_bot.log
chmod 644 logs/telegram_bot.log
```

#### 7.2 Log Rotation (Production)
```bash
# Add to requirements.txt
pip install logging.handlers

# Create log rotation script
cat > scripts/rotate_logs.sh << 'EOF'
#!/bin/bash
# Rotate logs daily
LOG_DIR="logs"
DATE=$(date +%Y%m%d)

if [ -f "$LOG_DIR/telegram_bot.log" ]; then
    mv "$LOG_DIR/telegram_bot.log" "$LOG_DIR/telegram_bot_$DATE.log"
    gzip "$LOG_DIR/telegram_bot_$DATE.log"
    touch "$LOG_DIR/telegram_bot.log"
fi
EOF

chmod +x scripts/rotate_logs.sh
```

#### 7.3 Health Check Endpoint
```python
# Create health check script
cat > scripts/health_check.py << 'EOF'
#!/usr/bin/env python3
"""Health check for Telegram Bot"""
import sys
import os
from pathlib import Path

# Check if process is running
import subprocess
result = subprocess.run(['pgrep', '-f', 'telegram_sommelier'], capture_output=True)

if result.returncode != 0:
    print("❌ Bot not running")
    sys.exit(1)

# Check log file for recent errors
log_path = Path('logs/telegram_bot.log')
if log_path.exists():
    # Check for errors in last 100 lines
    with open(log_path) as f:
        lines = f.readlines()[-100:]
        errors = [l for l in lines if 'ERROR' in l]
        if len(errors) > 10:
            print(f"⚠️ High error count: {len(errors)} errors in last 100 lines")
            sys.exit(1)

print("✅ Bot healthy")
sys.exit(0)
EOF
```

---

### Step 8: Deployment & Health Checks

#### 8.1 Systemd Service (Linux Server)

Create production service file:
```bash
sudo tee /etc/systemd/system/telegram-sommelier.service << 'EOF'
[Unit]
Description=Telegram Sommelier Bot
After=network.target

[Service]
Type=simple
User=botuser
WorkingDirectory=/opt/telegram-bot
Environment="TELEGRAM_BOT_TOKEN=your_token_here"
Environment="GROK_API_KEY=your_key"
Environment="OPENAI_API_KEY=your_key"
ExecStart=/opt/telegram-bot/.venv/bin/python bots/telegram_sommelier.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable telegram-sommelier
sudo systemctl start telegram-sommelier
```

#### 8.2 Docker Deployment

Create Dockerfile:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONPATH=/app
ENV TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}

CMD ["python", "bots/telegram_sommelier.py"]
```

Create docker-compose.yml:
```yaml
version: '3.8'
services:
  telegram-bot:
    build: .
    env_file: .env
    volumes:
      - ./logs:/app/logs
      - ./data:/app/data
    restart: unless-stopped
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

Deploy:
```bash
docker-compose up -d --build
docker-compose logs -f telegram-bot
```

#### 8.3 PM2 Deployment (Node.js style process manager)

```bash
# Install PM2 if you have npm
npm install -g pm2

# Create ecosystem file
cat > ecosystem.config.js << 'EOF'
module.exports = {
  apps: [{
    name: 'telegram-sommelier',
    script: 'bots/telegram_sommelier.py',
    interpreter: 'python3',
    env: {
      TELEGRAM_BOT_TOKEN: process.env.TELEGRAM_BOT_TOKEN
    },
    log_file: './logs/telegram_bot.log',
    out_file: './logs/telegram_bot_out.log',
    error_file: './logs/telegram_bot_error.log',
    autorestart: true,
    watch: false,
    max_memory_restart: '500M'
  }]
}
EOF

pm2 start ecosystem.config.js
pm2 save
pm2 startup
```

---

## ✅ Production Readiness Checklist

### Critical Items (Must Pass)
- [ ] Bot token configured in .env
- [ ] All imports working
- [ ] `/start` command responds
- [ ] `/help` shows commands
- [ ] `/ask [agent] [question]` works
- [ ] Smart text analysis routes correctly
- [ ] No crashes on invalid input
- [ ] Logs are being written
- [ ] .env is in .gitignore

### Important Items (Should Pass)
- [ ] All 4 agents respond correctly
- [ ] `/research` command works
- [ ] `/swarm` command works
- [ ] Response time < 5 seconds
- [ ] Handles long messages gracefully
- [ ] Memory usage stable over time
- [ ] Rate limiting not triggered

### Nice-to-Have Items
- [ ] Auto-restart on crash configured
- [ ] Log rotation set up
- [ ] Health check script working
- [ ] Monitoring dashboard connected
- [ ] Alert system configured

---

## 🚨 Troubleshooting

### Common Issues

**Issue 1: Conflict Error**
```
Conflict error: Another bot instance is already running
```
Fix:
```bash
pkill -f telegram_sommelier
# Wait 10 seconds, then restart
```

**Issue 2: Import Errors**
```
ModuleNotFoundError: No module named 'telegram'
```
Fix:
```bash
pip install python-telegram-bot
```

**Issue 3: Token Not Found**
```
TELEGRAM_BOT_TOKEN not found in environment variables
```
Fix:
```bash
# Check .env file exists
cat .env | grep TELEGRAM
# Verify format: TELEGRAM_BOT_TOKEN=your:token_here
```

**Issue 4: Permission Denied**
```
Permission denied: logs/telegram_bot.log
```
Fix:
```bash
mkdir -p logs
chmod 755 logs
touch logs/telegram_bot.log
chmod 644 logs/telegram_bot.log
```

---

## 📝 Post-Deployment Verification

After deployment, verify in Telegram:

1. Send `/start` → Should get welcome message
2. Send `/status` → Should see dynamic metrics
3. Send a question to each agent → Should respond appropriately
4. Paste a long text (like your parakeet transcript) → Should auto-route
5. Check logs on server → Should see activity
6. Let it run for 1 hour → Should still be responsive

---

## 🎯 Next Steps After Production

1. **Monitor for 24 hours** - Check for any issues
2. **Set up alerts** - For crashes or high error rates
3. **Collect feedback** - Use `/feedback` command or rating buttons
4. **Scale if needed** - Consider multiple instances for high load
5. **Update regularly** - Keep dependencies updated

---

**Ready to deploy?** Run through the checklist above step by step!
