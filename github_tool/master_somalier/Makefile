# Master Somalier Makefile

.PHONY: install install-dev test lint format clean build upload

# Installation
install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"
	pre-commit install

# Testing
test:
	pytest

test-cov:
	pytest --cov=master_somalier --cov-report=html

test-integration:
	pytest tests/integration/

# Code Quality
lint:
	mypy src/
	flake8 src/
	black --check src/

format:
	black src/
	isort src/

# Build and Distribution
build:
	python -m build

upload:
	python -m twine upload dist/*

upload-test:
	python -m twine upload --repository testpypi dist/

# Development
dev:
	pip install -e ".[dev]"
	pre-commit install
	python -m master_somalier.dashboard

# Documentation
docs:
	cd docs && make html

docs-serve:
	cd docs/_build/html && python -m http.server 8000

# Cleanup
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

# Docker
docker-build:
	docker build -t master-somalier .

docker-run:
	docker run -p 8501:8501 master-somalier

# Release
release: clean test lint build
	@echo "Ready for release! Run 'make upload' to publish."
