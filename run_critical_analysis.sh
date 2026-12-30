#!/bin/bash
# Analysiert kritische Pylint-Fehler

echo "🔍 Analysiere kritische Pylint-Fehler..."

# Generiere detaillierten Pylint-Report
pylint --output-format=text --reports=y --score=y . > pylint_full_report.txt 2>&1

# Extrahiere nur kritische Fehler (E-Codes)
echo "❌ KRITISCHE FEHLER (E-Codes):"
grep "^[^:]*:[0-9]*:[0-9]*: E[0-9]*:" pylint_full_report.txt | head -20

# Extrahiere Sicherheitswarnungen (spezifische W-Codes)
echo "⚠️  SICHERHEITSWARNUNGEN:"
grep -E "W0622|W0603|W0601|W1201" pylint_full_report.txt

# Zähle Probleme nach Kategorie
echo "📊 PROBLEMVERTEILUNG:"
echo "E-Fehler: $(grep -c "^[^:]*:[0-9]*:[0-9]*: E[0-9]*:" pylint_full_report.txt)"
echo "W-Warnungen: $(grep -c "^[^:]*:[0-9]*:[0-9]*: W[0-9]*:" pylint_full_report.txt)"
echo "C-Konventionen: $(grep -c "^[^:]*:[0-9]*:[0-9]*: C[0-9]*:" pylint_full_report.txt)"
echo "R-Refactoring: $(grep -c "^[^:]*:[0-9]*:[0-9]*: R[0-9]*:" pylint_full_report.txt)"
