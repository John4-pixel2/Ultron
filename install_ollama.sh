#!/bin/bash
# Ollama Installation Script für macOS

echo "🤖 Installiere Ollama für Local LLM..."

# Methode 1: Offizieller Installer
echo "📥 Lade Ollama Installer herunter..."
curl -fsSL https://ollama.com/install.sh | sh

# Warte kurz
sleep 2

# Methode 2: Homebrew (falls erster Versuch fehlschlägt)
if ! command -v ollama &> /dev/null; then
    echo "🍺 Versuche Homebrew Installation..."
    if command -v brew &> /dev/null; then
        brew install ollama
    else
        echo "❌ Homebrew nicht gefunden. Bitte installiere Homebrew zuerst."
    fi
fi

# Check ob Ollama jetzt funktioniert
if command -v ollama &> /dev/null; then
    echo "✅ Ollama erfolgreich installiert!"
    echo "🚀 Starte Ollama Server..."
    ollama serve &
    
    echo "⏳ Warte 5 Sekunden auf Server..."
    sleep 5
    
    echo "📦 Lade phi3:mini Modell herunter (ca. 2GB)..."
    ollama pull phi3:mini
    
    echo "🎉 Ollama Setup komplett!"
    echo "🧪 Teste Local LLM:"
    echo '   ollama run phi3:mini "Was ist 2+2?"'
else
    echo "❌ Ollama Installation fehlgeschlagen"
    echo "💡 Manuelles Setup:"
    echo "   1. Besuche https://ollama.com/"
    echo "   2. Lade macOS Installer herunter"
    echo "   3. Führe installer aus"
    echo "   4. Starte Terminal neu"
    echo "   5. Führe aus: ollama pull phi3:mini"
fi
