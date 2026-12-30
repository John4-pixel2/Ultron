# Makefile für Code-Qualität

.PHONY: help install quality-check fix-auto fix-manual test coverage clean

help:  ## Zeigt diese Hilfe an
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Installiert alle Abhängigkeiten
	pip install -r requirements.txt
	pip install pylint black isort flake8 mypy bandit coverage pytest pre-commit
	pre-commit install

quality-check:  ## Führt vollständige Qualitätsprüfung durch
	@echo "🔍 Starte Qualitätsprüfung..."
	@echo "📦 Black Check..."
	black --check --diff .
	@echo "📋 isort Check..."
	isort --check-only --diff .
	@echo "🔧 Flake8 Check..."
	flake8 .
	@echo "🐍 Pylint Check..."
	pylint --score=y .
	@echo "🔒 Bandit Security Check..."
	bandit -r . -f json -o bandit-report.json
	@echo "✅ Qualitätsprüfung abgeschlossen!"

fix-auto:  ## Behebt automatisch behebbare Probleme
	@echo "🔧 Automatische Korrekturen..."
	autoflake --remove-unused-variables --remove-all-unused-imports --remove-duplicate-keys --expand-star-imports --in-place --recursive .
	black .
	isort .
	@echo "✅ Automatische Korrekturen abgeschlossen!"

fix-manual:  ## Zeigt manuelle Korrekturen an
	@echo "📋 Manuelle Korrekturen erforderlich:"
	pylint --output-format=text . | grep -E "^[^:]*:[0-9]*:[0-9]*: [EW][0-9]*:" | head -20

test:  ## Führt Tests aus
	pytest -v

coverage:  ## Führt Tests mit Coverage aus
	coverage run -m pytest
	coverage report
	coverage html

clean:  ## Bereinigt temporäre Dateien
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .coverage htmlcov/ .pytest_cache/ bandit-report.json pylint-report.txt

# Spezifische Pylint-Befehle
pylint-critical:  ## Zeigt nur kritische Pylint-Fehler
	pylint --disable=all --enable=E . || true

pylint-score:  ## Zeigt nur Pylint-Score
	pylint --score=y . 2>&1 | grep "Your code has been rated at"

pylint-detailed:  ## Detaillierter Pylint-Report
	pylint --output-format=text --reports=y . > pylint-detailed-report.txt
	@echo "📄 Detaillierter Report in pylint-detailed-report.txt gespeichert"


# Auto-added by Self-Improving Swarm
auto-echo__terminal_capab:
	python3 scripts/auto_echo__terminal_capab.py

# Auto-added by Self-Improving Swarm
auto-response___curl_post:
	python3 scripts/auto_response___curl_post.py

# Auto-added by Self-Improving Swarm
auto-_h__content_type__ap:
	python3 scripts/auto__h__content_type__ap.py

# Auto-added by Self-Improving Swarm
auto-_h__x_api_key___api_:
	python3 scripts/auto__h__x_api_key___api_.py
