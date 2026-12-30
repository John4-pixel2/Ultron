from setuptools import find_packages, setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="master-somalier",
    version="1.0.0",
    author="Master Somalier Team",
    author_email="team@master-somalier.ai",
    description="AI-powered technology consultant and strategic advisor",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://git1file.com/your-org/master-somalier",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "asyncio",
        "pathlib",
        "typing",
        "datetime",
        "json",
        "dataclasses",
        "enum34; python_version<'3.8'",
        "crewai>=1.0.0",
        "openai>=1.0.0",
        "anthropic>=0.5.0",
        "pydantic>=2.0.0",
        "rich>=13.0.0",
        "click>=8.0.0",
        "pyyaml>=6.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "isort>=5.0.0",
            "mypy>=1.0.0",
            "pre-commit>=3.0.0",
        ],
        "dashboard": [
            "streamlit>=1.28.0",
            "plotly>=5.0.0",
            "pandas>=2.0.0",
        ],
        "monitoring": [
            "prometheus-client>=0.17.0",
            "grafana-api>=1.0.0",
        ],
        "crewai": [
            "crewai>=1.10.1",
            "openlit>=1.36.8",
        ],
    },
    entry_points={
        "console_scripts": [
            "sommelier=master_somalier.cli:main",
            "sommelier-analyze=master_somalier.commands:analyze",
            "sommelier-dashboard=master_somalier.dashboard:run",
        ],
    },
    include_package_data=True,
    package_data={
        "master_somalier": ["config/*.yaml", "templates/*.json"],
    },
)
