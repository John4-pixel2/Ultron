#!/bin/bash
# Quick Setup Script für OpenRouter + Deep Agents

echo "🚀 DEEP AGENTS QUICK SETUP"
echo "=========================="

echo ""
echo "📋 CHECKLISTE:"
echo "□ OpenRouter Konto erstellt: https://openrouter.ai/"
echo "□ Credits hinzugefügt: https://openrouter.ai/settings/credits"
echo "□ API Key erstellt: https://openrouter.ai/settings/keys"
echo ""

read -p "🔑 Dein OpenRouter API Key (sk-or-v1-...): " api_key

if [[ $api_key == sk-or-v1-* ]]; then
    echo "✅ API Key Format korrekt"

    # Setze temporäre Variable
    export OPENROUTER_API_KEY=$api_key
    echo "✅ OPENROUTER_API_KEY gesetzt"

    # Füge zu ~/.zshrc hinzu
    echo "export OPENROUTER_API_KEY=$api_key" >> ~/.zshrc
    echo "✅ Permanent in ~/.zshrc gespeichert"

    echo ""
    echo "🧪 TESTE VERBINDUNG..."
    python3 openrouter_test.py

    echo ""
    echo "🏦 START BANKING DEMO..."
    python3 banking_deep_agents_poc.py

else
    echo "❌ API Key Format falsch. Muss mit 'sk-or-v1-' beginnen"
fi
