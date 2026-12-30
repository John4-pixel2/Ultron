import os
import subprocess
from pathlib import Path


def run_command(cmd, cwd=None):
    print(f"Running: {cmd}")
    subprocess.run(cmd, shell=True, check=True, cwd=cwd)


def create_file(path, content):
    """Helper function to create a file with the given content."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        f.write(content)
    print(f"Created {path}")


def main():
    print("🚀 Setting up AI-Powered Development Environment")
    dirs = [
        "src/ai_swarm_supervisor/components",
        "tests/unit/components",
        "tests/integration",
        ".github/workflows",
        "docs/components",
        "scripts",
    ]
    for d in dirs:
        os.makedirs(d, exist_ok=True)
        print(f"Created directory: {d}")
    requirements = "aiohttp>=3.8.0\npytest>=7.0.0\npytest-asyncio>=0.20.0\npytest-cov>=4.0.0\nblack>=22.0.0\nisort>=5.10.0\nmypy>=0.910\npre-commit>=2.15.0\nopenai>=0.27.0\npython-dotenv>=0.19.0\njinja2>=3.0.0\n"
    create_file("requirements-dev.txt", requirements)
    workflow = "name: CI\n\non: [push, pull_request]\n\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n    - uses: actions/checkout@v3\n    - name: Set up Python\n      uses: actions/setup-python@v4\n      with:\n        python-version: '3.10'\n    - name: Install dependencies\n      run: |\n        python -m pip install --upgrade pip\n        pip install -e .[test]\n    - name: Run tests\n      run: |\n        pytest --cov=src --cov-report=xml\n    - name: Upload coverage\n      uses: codecov/codecov-action@v3\n"
    create_file(".github/workflows/ci.yml", workflow)
    create_file(
        ".env", "# Add your OpenAI API key here\nOPENAI_API_KEY=your-api-key-here\n"
    )
    create_file(
        ".gitignore",
        "__pycache__/\n*.py[cod]\n*$py.class\n*.so\n.Python\nbuild/\ndevelop-eggs/\ndist/\ndownloads/\neggs/\n.eggs/\nlib/\nlib64/\nparts/\nsdist/\nvar/\nwheels/\n*.egg-info/\n.installed.cfg\n*.egg\n.venv\nenv/\nvenv/\nENV/\nenv.bak/\nvenv.bak/\n.env\n.coverage\nhtmlcov/\n.pytest_cache/\n.mypy_cache/\n*.log\n",
    )
    setup_py = 'from setuptools import setup, find_packages\n\nsetup(\n    name="ai_swarm_supervisor",\n    version="0.1.0",\n    packages=find_packages(where="src"),\n    package_dir={"": "src"},\n    install_requires=[\n        "aiohttp>=3.8.0",\n        "python-dotenv>=0.19.0",\n        "openai>=0.27.0",\n    ],\n    extras_require={\n        "test": [\n            "pytest>=7.0.0",\n            "pytest-asyncio>=0.20.0",\n            "pytest-cov>=4.0.0",\n        ],\n        "dev": [\n            "black>=22.0.0",\n            "isort>=5.10.0",\n            "mypy>=0.910",\n            "pre-commit>=2.15.0",\n        ],\n    },\n    python_requires=">=3.8",\n)\n'
    create_file("setup.py", setup_py)
    create_file(
        "src/ai_swarm_supervisor/__init__.py", '"""AI Swarm Supervisor package."""\n'
    )
    create_file(
        "src/ai_swarm_supervisor/components/__init__.py",
        '"""AI Swarm Supervisor components package."""\n',
    )
    create_file("scripts/__init__.py", '"""Scripts package."""\n')
    print("\n✅ Setup complete!")
    print("\nNext steps:")
    print("1. Add your OpenAI API key to the .env file")
    print("2. Run: python -m venv .venv")
    print("3. Run: source .venv/bin/activate (or .venv\\Scripts\\activate on Windows)")
    print("4. Run: pip install -r requirements-dev.txt")
    print("5. Run: pre-commit install")


if __name__ == "__main__":
    main()
