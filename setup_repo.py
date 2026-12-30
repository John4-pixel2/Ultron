#!/usr/bin/env python3
"""
🚀 Master Sommelier Repository Setup
Prepare the repository for open-source release
"""

import os
import shutil
from pathlib import Path

def create_github_ready_structure():
    """Create GitHub-ready repository structure"""
    
    # Create necessary directories
    directories = [
        "docs",
        "tests",
        "examples",
        ".github/workflows",
        "assets/images"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    # Move files to proper locations
    file_moves = {
        "README_MASTER_SOMMELIER.md": "README.md",
        "CONTRIBUTING.md": "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md": "CODE_OF_CONDUCT.md",
        "minimal_dashboard.py": "dashboard/main.py",
        "simple_launcher.py": "launch.py",
        "src/core/knowledge/centralized_manager.py": "src/core/knowledge/centralized_manager.py",
        "src/ai/agents/master_sommelier.py": "src/ai/agents/master_sommelier.py",
        "src/ui/notegpt_chat.py": "src/ui/notegpt_chat.py"
    }
    
    for dest, src in file_moves.items():
        if Path(src).exists():
            Path(dest).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
            print(f"✅ Copied: {src} -> {dest}")
    
    # Create GitHub workflow
    workflow_content = """name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    strategy:
      matrix:
        python-version: [3.8, 3.9, "3.10", "3.11"]
    
    steps:
    - uses: actions/checkout@v4
    
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
    
    - name: Lint with flake8
      run: |
        flake8 src tests --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 src tests --count --exit-zero --max-complexity=10 --max-line-length=88 --statistics
    
    - name: Test with pytest
      run: |
        pytest tests/ -v --cov=src --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v4
    
    - name: Deploy to GitHub Pages
      uses: peaceiris/actions-gh-pages@v3
      with:
        github_token: ${{ secrets.GITHUB_TOKEN }}
        publish_dir: ./docs
"""
    
    with open(".github/workflows/ci.yml", "w") as f:
        f.write(workflow_content)
    
    print("✅ Created GitHub workflow")
    
    # Create LICENSE
    license_content = """MIT License

Copyright (c) 2026 Master Sommelier

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
    
    with open("LICENSE", "w") as f:
        f.write(license_content)
    
    print("✅ Created LICENSE")
    
    # Create .gitignore
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
ENV/
.venv/
.env/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Project specific
*.db
*.sqlite
*.sqlite3
logs/
data/
memory/
uploads/
temp/

# Streamlit
.streamlit/

# Jupyter Notebook
.ipynb_checkpoints

# pytest
.coverage
htmlcov/
.pytest_cache/

# mypy
.mypy_cache/
.dmypy.json
dmypy.json
"""
    
    with open(".gitignore", "w") as f:
        f.write(gitignore_content)
    
    print("✅ Created .gitignore")

def create_slack_playbook():
    """Create Slack community playbook"""
    
    playbook = """# 🚀 Master Sommelier Slack Community Playbook

## 📋 Pre-Launch Checklist (1-2 hours)

### ✅ Repository Readiness
- [ ] Killer README with demo GIF/video
- [ ] CONTRIBUTING.md with clear guidelines
- [ ] CODE_OF_CONDUCT.md
- [ ] LICENSE (MIT)
- [ ] .github/workflows/ci.yml
- [ ] "good first issue" labels created
- [ ] Code of Conduct
- [ ] Clear one-liner: "Local-first proactive AI partner for Streamlit + Telegram devs"

### ✅ Demo Preparation
- [ ] Record demo GIF showing proactive assistant
- [ ] Create compelling screenshots
- [ ] Test installation instructions
- [ ] Verify all links work

## 🎯 Target Slack Communities

### 1. LangChain Community Slack (PRIORITY 1)
**Join:** https://www.langchain.com/join-community
**Post in:** #showcase or #agents
**Why:** Thousands of agent builders, perfect match

### 2. Agenta HQ Slack (PRIORITY 2)
**Join:** https://join.slack.com/t/agenta-hq/shared_invite/zt-37pnbp5s6-mbBrPL863d_oLB61GSNFjw
**Why:** AI agents & open-source contributors

### 3. DataTalksClub (PRIORITY 3)
**Join:** Search "DataTalks.Club" on Slack directory
**Why:** 78k+ members, very active

### 4. PySlackers (PRIORITY 4)
**Join:** Google "PySlackers Slack"
**Why:** 38k Python devs

### 5. AI Accelerator Institute (PRIORITY 5)
**Join:** LinkedIn page has invite
**Why:** 9k+ applied AI professionals

## 📝 Winning Post Template

### Step 1: Warm Up (1-2 days before posting)
- Join the community
- Introduce yourself in #introductions
- Answer 2-3 questions to build credibility
- Like and comment on others' posts

### Step 2: The Post (copy-paste ready)

```
Hey everyone 👋

I just open-sourced Master Sommelier — a local-first proactive AI partner that lives inside your Streamlit dashboard + Telegram bot.

It now has:
🧠 Unified knowledge base (migrates old JSON files automatically)
🍷 Proactive code analysis and security reviews
💬 NoteGPT-style chat interface with file upload
🔍 Full-text search across all accumulated knowledge
🚀 Ollama support for local LLMs

Demo GIF + repo: [link]

Looking for co-maintainers and early contributors (especially React/Streamlit or agent experts).

Happy to hop on a quick call if anyone wants to pair-program the next piece!

Repo: github.com/yourname/master-sommelier
```

### Step 3: Follow Up
- Respond to every comment within 24 hours
- Offer to help with setup issues
- Create "good first issue" tags for interested contributors
- Schedule 1:1 calls with serious contributors

## 🎯 Expected Results

Based on similar projects:
- **Week 1**: 5-15 interested developers
- **Week 2**: 2-5 actual contributors
- **Month 1**: 50+ GitHub stars, 10+ contributors
- **Month 2**: Community features, first PRs merged

## 🚀 Success Metrics

### Engagement Metrics
- GitHub stars and forks
- Slack discussion engagement
- PR submissions and issues
- Demo GIF views

### Community Health
- Contributor diversity
- Retention rate
- Documentation improvements
- Community-led features

## 📞 Follow-up Strategy

### Day 1-3
- Monitor responses hourly
- Answer all questions
- Thank every commenter
- Offer setup help

### Week 1
- Post progress updates
- Highlight first contributors
- Create contributor spotlight
- Share learning resources

### Week 2-4
- Host community call
- Create contributor onboarding
- Share roadmap and feature voting
- Celebrate milestones

## 🔧 Technical Preparation

### Demo Assets
- [ ] 30-second demo GIF (screen recording)
- [ ] 3-5 compelling screenshots
- [ ] Installation video (2-3 minutes)
- [ ] Feature overview video

### Content Creation
- [ ] Blog post announcement
- [ ] Twitter thread
- [ ] LinkedIn post
- [ ] Hacker News ready

### Issue Templates
- [ ] Bug report template
- [ ] Feature request template
- [ ] Question template
- [ ] Contributor introduction template

## 🎉 Launch Day Checklist

### Pre-Launch (Hour 0)
- [ ] All demo assets uploaded
- [ ] Repository pushed and tagged
- [ ] Links tested and working
- [ ] Communities joined and warmed up

### Launch (Hour 1)
- [ ] Post in LangChain Slack #showcase
- [ ] Post in Agenta HQ Slack #general
- [ ] Tweet announcement thread
- [ ] LinkedIn post

### Post-Launch (Hours 2-24)
- [ ] Monitor all channels
- [ ] Respond within 2 hours
- [ ] Help with setup issues
- [ ] Create first "good first issue"

## 📈 Scaling Strategy

### If Traction is Low (<5 responses)
- Post in additional communities
- Reach out personally to active members
- Offer 1:1 demos
- Write detailed blog post

### If Traction is High (10+ responses)
- Create Discord server
- Schedule community call
- Establish contributor guidelines
- Plan first community feature

## 🏆 Long-term Community Building

### Ongoing Engagement
- Weekly progress updates
- Monthly community calls
- Contributor spotlight series
- Roadmap transparency

### Contributor Recognition
- README acknowledgments
- Release notes mentions
- Swag and stickers
- Maintainer access for top contributors

### Content Strategy
- Tutorial series
- Use case showcases
- Technical deep-dives
- Community stories

---

**Remember**: The key is authentic engagement. Don't just post and disappear. Be present, helpful, and genuinely interested in building something together! 🚀
"""
    
    with open("SLACK_PLAYBOOK.md", "w") as f:
        f.write(playbook)
    
    print("✅ Created Slack playbook")

def main():
    """Main setup function"""
    print("🚀 Setting up Master Sommelier repository for open-source release...")
    
    create_github_ready_structure()
    create_slack_playbook()
    
    print("\n✅ Repository setup complete!")
    print("\n📋 Next Steps:")
    print("1. Review the generated files")
    print("2. Add your demo GIF to assets/images/")
    print("3. Update README.md with your actual repo links")
    print("4. Test the installation process")
    print("5. Follow the SLACK_PLAYBOOK.md for community launch")
    
    print("\n🎯 Ready to launch! Your repository is now contributor-ready.")

if __name__ == "__main__":
    main()
