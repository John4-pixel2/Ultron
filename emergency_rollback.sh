#!/bin/bash
# Notfall-Rollback bei kritischen Problemen

echo "🚨 Notfall-Rollback wird ausgeführt..."

# Backup wiederherstellen
if [ -d "backup_before_pylint_fixes" ]; then
    echo "📦 Stelle Backup wieder her..."
    cp -r backup_before_pylint_fixes/* .
    echo "✅ Backup wiederhergestellt"
else
    echo "❌ Kein Backup gefunden!"
    exit 1
fi

# Tests ausführen
echo "🧪 Führe Tests aus..."
python -m pytest

if [ $? -eq 0 ]; then
    echo "✅ Tests erfolgreich - Rollback abgeschlossen"
else
    echo "❌ Tests fehlgeschlagen - Manuelle Intervention erforderlich"
    exit 1
fi
