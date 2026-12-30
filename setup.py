from setuptools import find_packages, setup

setup(
    name="ai-banking",
    version="0.1",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[],
    python_requires=">=3.8",
)
