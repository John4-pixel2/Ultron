#!/bin/bash

# Validierungsscript für beide Komponenten

echo "🚀 Starte Validierung der Korrekturen..."
echo "========================================"

# Erstelle Test-Umgebung
python -m venv validation_env
source validation_env/bin/activate
pip install pylint pytest unittest-xml-reporting

# Führe Validierung durch
echo "📋 Führe strukturierte Tests durch..."
python tests/validation_runner.py

# Prüfe Exit-Code
if [ $? -eq 0 ]; then
    echo "✅ Alle Validierungen erfolgreich!"
    echo "📄 Detaillierte Ergebnisse in validation_results.json"
else
    echo "❌ Validierung fehlgeschlagen!"
    echo "🔍 Prüfe Logs für Details"
    exit 1
fi

# Cleanup
deactivate
