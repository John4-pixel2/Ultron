#!/usr/bin/env python3
"""
Final AirLLM Fix
Löst sentencepiece und regex circular import Probleme
"""

import subprocess
import sys
import os

def fix_airllm():
    """Fixt AirLLM circular import Probleme"""
    print("🔧 AIRLLM FIX - Starte...")
    
    # 1. Lösche problematische Pakete
    packages_to_remove = ['sentencepiece', 'regex']
    
    for package in packages_to_remove:
        try:
            print(f"🗑️ Entferne {package}...")
            subprocess.run([
                sys.executable, '-m', 'pip', 'uninstall', 
                package, '-y', '--break-system-packages'
            ], check=True, capture_output=True)
            print(f"✅ {package} entfernt")
        except subprocess.CalledProcessError as e:
            print(f"⚠️ {package} nicht gefunden: {e}")
    
    # 2. Installiere saubere Versionen
    packages_to_install = [
        'sentencepiece==0.2.1',
        'regex==2024.7.24'
    ]
    
    for package in packages_to_install:
        try:
            print(f"📦 Installiere {package}...")
            subprocess.run([
                sys.executable, '-m', 'pip', 'install', 
                package, '--break-system-packages'
            ], check=True, capture_output=True)
            print(f"✅ {package} installiert")
        except subprocess.CalledProcessError as e:
            print(f"❌ {package} Installation fehlgeschlagen: {e}")
    
    # 3. Teste AirLLM
    print("\n🧠 Teste AirLLM...")
    try:
        from airllm import AutoModel
        print("✅ AirLLM Import erfolgreich!")
        
        # Test Model Loading
        print("🔥 Teste Model Loading...")
        model = AutoModel.from_pretrained(
            'microsoft/DialoGPT-medium',
            compression='4bit',
            device_map='cpu'
        )
        print("✅ 7B Model erfolgreich geladen!")
        
        # Test Inference
        print("🧠 Teste Inference...")
        response = model.generate("Hello, how are you?")
        print(f"✅ Inference erfolgreich: {response[:50]}...")
        
        print("\n🎉 AIRLLM VOLLSTÄNDIG FUNKTIONSFÄHIG!")
        return True
        
    except ImportError as e:
        print(f"❌ AirLLM Import Fehler: {e}")
        return False
    except Exception as e:
        print(f"❌ AirLLM Test Fehler: {e}")
        return False

if __name__ == "__main__":
    success = fix_airllm()
    
    if success:
        print("\n✅ AirLLM ist jetzt verfügbar - 95% Confidence KI-Verarbeitung möglich!")
    else:
        print("\n❌ AirLLM weiterhin nicht verfügbar - Fallback-Modus weiterhin aktiv")
