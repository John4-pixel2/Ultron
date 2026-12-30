#!/bin/bash

# Lösung 1: PYTHONPATH für aktuelle Session setzen

echo "🔧 Konfiguriere PYTHONPATH..."

# Finde Projekt-Root
PROJECT_ROOT=$(pwd)
echo "📍 Projekt-Root: $PROJECT_ROOT"

# Setze PYTHONPATH
export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"
echo "✅ PYTHONPATH gesetzt: $PYTHONPATH"

# Teste Import
echo "🧪 Teste Import..."
python -c "
try:
    import src.ai.project_architect_ai
    print('✅ Import erfolgreich!')
except ImportError as e:
    print(f'❌ Import fehlgeschlagen: {e}')
"

# Permanente Lösung für Bash
echo "💾 Für permanente Lösung füge folgende Zeile zu ~/.bashrc hinzu:"
echo "export PYTHONPATH=\"$PROJECT_ROOT:\$PYTHONPATH\""
