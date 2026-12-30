# Contributing to Master Sommelier 🍷

Thank you for your interest in contributing to Master Sommelier! We're building a local-first proactive AI partner that helps developers with code analysis, security reviews, and project optimization.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Streamlit
- SQLite (comes with Python)
- Optional: Ollama for local LLM support

### Setup Development Environment
```bash
# Clone the repository
git clone https://github.com/yourname/master-sommelier.git
cd master-sommelier

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize the knowledge base (migrates existing data automatically)
python -c "from src.core.knowledge.centralized_manager import knowledge_manager; print('Knowledge base ready!')"

# Launch the development dashboard
streamlit run launch_enhanced_system.py
```

## 🏗️ Project Structure

```
master-sommelier/
├── src/
│   ├── ai/agents/
│   │   ├── master_sommelier.py     # Main proactive AI agent
│   │   └── ...                      # Other AI agents
│   ├── core/knowledge/
│   │   └── centralized_manager.py  # Unified knowledge base
│   └── ui/
│       └── notegpt_chat.py         # NoteGPT-style chat interface
├── dashboard/
│   └── main.py                     # Enhanced Streamlit dashboard
├── scripts/                        # Utility scripts
├── tests/                          # Test suite
├── docs/                          # Documentation
├── launch_enhanced_system.py       # System launcher
├── requirements.txt               # Dependencies
└── README.md                      # Project documentation
```

## 🎯 How to Contribute

### 1. Find an Issue
- Check [Issues with "good first issue" label](https://github.com/yourname/master-sommelier/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
- Look for [Issues with "help wanted" label](https://github.com/yourname/master-sommelier/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)
- [Create a new issue](https://github.com/yourname/master-sommelier/issues/new) to discuss your idea

### 2. Fork and Clone
```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/master-sommelier.git
cd master-sommelier

# Add upstream repository
git remote add upstream https://github.com/yourname/master-sommelier.git
```

### 3. Create a Branch
```bash
# Create a feature branch
git checkout -b feature/your-feature-name

# Or for a bug fix
git checkout -b fix/bug-description
```

### 4. Make Your Changes
- Follow the existing code style (PEP 8)
- Add tests for new functionality
- Update documentation if needed
- Ensure all tests pass

### 5. Test Your Changes
```bash
# Run the test suite
python -m pytest tests/

# Test the dashboard locally
streamlit run launch_enhanced_system.py

# Test the chat interface
streamlit run src/ui/notegpt_chat.py
```

### 6. Submit a Pull Request
```bash
# Commit your changes
git add .
git commit -m "feat: add your feature description"

# Push to your fork
git push origin feature/your-feature-name

# Create a pull request on GitHub
```

## 🧩 Contribution Areas

### 🎨 Frontend/UI
- **Streamlit Dashboard**: Enhance the dashboard with new widgets and visualizations
- **Chat Interface**: Improve the NoteGPT-style chat interface
- **Mobile Responsiveness**: Make the interface mobile-friendly

### 🤖 AI/ML Features
- **Local LLM Integration**: Add support for more local LLM providers
- **New Analysis Types**: Implement code patterns, performance analysis
- **Proactive Insights**: Enhance the proactive suggestion system

### 🔧 Backend/Core
- **Knowledge Base**: Improve the centralized knowledge manager
- **Performance**: Optimize database queries and response times
- **Security**: Enhance security features and data protection

### 📚 Documentation
- **Tutorials**: Create step-by-step guides
- **API Documentation**: Document internal APIs
- **Examples**: Add more usage examples

### 🧪 Testing
- **Unit Tests**: Increase test coverage
- **Integration Tests**: Test component interactions
- **E2E Tests**: Test complete user workflows

## 📝 Development Guidelines

### Code Style
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) for Python code
- Use descriptive variable and function names
- Add type hints where appropriate
- Include docstrings for all public functions and classes

### Commit Messages
Use [Conventional Commits](https://www.conventionalcommits.org/) format:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `style:` for code style changes
- `refactor:` for code refactoring
- `test:` for adding or updating tests
- `chore:` for maintenance tasks

Examples:
```
feat: add Ollama integration for local LLM support
fix: resolve knowledge base migration issue
docs: update API documentation
```

### Testing
- Write tests for all new functionality
- Ensure all tests pass before submitting PR
- Aim for high code coverage
- Use descriptive test names

## 🐛 Bug Reports

When reporting bugs, please include:
- **Description**: Clear description of the issue
- **Steps to Reproduce**: Detailed steps to reproduce the issue
- **Expected Behavior**: What you expected to happen
- **Actual Behavior**: What actually happened
- **Environment**: OS, Python version, browser/version
- **Screenshots**: If applicable, include screenshots

## 💡 Feature Requests

For feature requests:
- **Use Case**: Describe the problem you're trying to solve
- **Proposed Solution**: How you envision the feature working
- **Alternatives**: Any alternative solutions you've considered
- **Additional Context**: Any other relevant information

## 🤝 Community Guidelines

### Code of Conduct
Please be respectful and inclusive. Follow our [Code of Conduct](CODE_OF_CONDUCT.md).

### Getting Help
- **Discussions**: Use GitHub Discussions for questions
- **Issues**: Use GitHub Issues for bug reports and feature requests
- **Slack**: Join our community Slack (link in README)

### Recognition
- Contributors are recognized in our README
- Top contributors get maintainer access
- We highlight community contributions in our releases

## 🏆 Recognition System

### Contributor Levels
- **🌱 New Contributor**: First PR merged
- **🚀 Regular Contributor**: 5+ PRs merged
- **⭐ Core Contributor**: 10+ PRs merged
- **👑 Maintainer**: Trusted contributor with commit access

### Benefits
- **Recognition**: Listed in README and releases
- **Influence**: Vote on project direction
- **Access**: Early access to new features
- **Swag**: Master Sommelier stickers and merch

## 📞 Getting in Touch

- **GitHub Issues**: For bugs and feature requests
- **GitHub Discussions**: For general questions
- **Slack**: For real-time chat
- **Email**: maintainers@master-sommelier.dev

## 📄 License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).

---

Thank you for contributing to Master Sommelier! 🍷

Every contribution, no matter how small, helps make this project better for everyone.
