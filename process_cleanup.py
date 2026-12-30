#!/usr/bin/env python3
"""
PROCESS CLEANUP
Beendet blockierende Prozesse für Masterschool Lesson Completion
"""

import subprocess
import time
import os

def run_command(cmd):
    """Führt Kommando aus und gibt Ergebnis zurück"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except subprocess.TimeoutExpired:
        return "", "Timeout", 1
    except Exception as e:
        return "", str(e), 1

def find_and_kill_processes():
    """Findet und beendet blockierende Prozesse"""
    print("🔍 PROCESS CLEANUP")
    print("=" * 40)
    
    # Prozesse suchen
    processes_to_kill = []
    
    # 1. Python Prozesse
    print("🐍 Suche Python Prozesse...")
    stdout, stderr, code = run_command("ps aux | grep python | grep -v grep")
    
    if stdout:
        lines = stdout.split('\n')
        for line in lines:
            if 'masterschool' in line.lower() or 'chromedriver' in line.lower():
                parts = line.split()
                if len(parts) > 1:
                    pid = parts[1]
                    processes_to_kill.append({
                        'pid': pid,
                        'cmd': ' '.join(parts[10:]),
                        'type': 'python'
                    })
    
    # 2. ChromeDriver Prozesse
    print("🌐 Suche ChromeDriver Prozesse...")
    stdout, stderr, code = run_command("ps aux | grep chromedriver | grep -v grep")
    
    if stdout:
        lines = stdout.split('\n')
        for line in lines:
            if line.strip():
                parts = line.split()
                if len(parts) > 1:
                    pid = parts[1]
                    processes_to_kill.append({
                        'pid': pid,
                        'cmd': ' '.join(parts[10:]),
                        'type': 'chromedriver'
                    })
    
    # 3. Chrome Prozesse
    print("🌐 Suche Chrome Prozesse...")
    stdout, stderr, code = run_command("ps aux | grep -i chrome | grep -v grep")
    
    if stdout:
        lines = stdout.split('\n')
        for line in lines:
            if line.strip() and 'Google Chrome' in line:
                parts = line.split()
                if len(parts) > 1:
                    pid = parts[1]
                    processes_to_kill.append({
                        'pid': pid,
                        'cmd': ' '.join(parts[10:]),
                        'type': 'chrome'
                    })
    
    print(f"\n📊 Gefundene Prozesse: {len(processes_to_kill)}")
    
    # Prozesse beenden
    killed_count = 0
    for process in processes_to_kill:
        print(f"\n🔫 Beende Prozess {process['pid']} ({process['type']})")
        print(f"   CMD: {process['cmd'][:80]}...")
        
        # SIGTERM zuerst
        stdout, stderr, code = run_command(f"kill {process['pid']}")
        
        if code == 0:
            print(f"   ✅ SIGTERM gesendet")
            killed_count += 1
            
            # Warten und prüfen ob Prozess noch läuft
            time.sleep(2)
            stdout, stderr, code = run_command(f"ps -p {process['pid']}")
            
            if code == 0:  # Prozess läuft noch
                print(f"   ⚠️ Prozess läuft noch, sende SIGKILL")
                stdout, stderr, code = run_command(f"kill -9 {process['pid']}")
                
                if code == 0:
                    print(f"   ✅ SIGKILL gesendet")
                else:
                    print(f"   ❌ SIGKILL fehlgeschlagen: {stderr}")
        else:
            print(f"   ❌ SIGTERM fehlgeschlagen: {stderr}")
    
    print(f"\n🎯 Zusammenfassung:")
    print(f"   Gefundene Prozesse: {len(processes_to_kill)}")
    print(f"   Beendet: {killed_count}")
    
    return killed_count > 0

def check_system_status():
    """Prüft System-Status"""
    print("\n🔍 SYSTEM STATUS CHECK")
    print("=" * 40)
    
    # Memory Check
    print("💾 Memory Status:")
    stdout, stderr, code = run_command("free -h")
    if stdout:
        print(f"   {stdout}")
    
    # Disk Check
    print("💿 Disk Status:")
    stdout, stderr, code = run_command("df -h .")
    if stdout:
        print(f"   {stdout}")
    
    # Process Count
    print("🔄 Process Count:")
    stdout, stderr, code = run_command("ps aux | wc -l")
    if stdout:
        print(f"   {stdout.strip()} Prozesse")
    
    # Load Average
    print("⚡ Load Average:")
    stdout, stderr, code = run_command("uptime")
    if stdout:
        load_part = stdout.split("load average:")[1].strip() if "load average:" in stdout else "N/A"
        print(f"   {load_part}")

def cleanup_temp_files():
    """Räumt temporäre Dateien auf"""
    print("\n🧹 TEMP FILE CLEANUP")
    print("=" * 40)
    
    temp_files = [
        "masterschool_jwt_token.json",
        "lesson_completion_*.json",
        "*_results_*.json",
        "*.log"
    ]
    
    cleaned_count = 0
    
    for pattern in temp_files:
        stdout, stderr, code = run_command(f"ls -la {pattern} 2>/dev/null")
        if stdout:
            files = stdout.split('\n')
            for file_line in files:
                if file_line.strip() and not file_line.startswith('total'):
                    filename = file_line.split()[-1]
                    stdout, stderr, code = run_command(f"rm -f {filename}")
                    if code == 0:
                        print(f"   🗑️ {filename}")
                        cleaned_count += 1
    
    print(f"\n📊 Aufgeräumte Dateien: {cleaned_count}")

def main():
    """Main Execution"""
    print("🚀 MASTERSCHOOL PROCESS CLEANUP")
    print("=" * 50)
    print("Beendet blockierende Prozesse für Lesson Completion")
    print("=" * 50)
    
    # 1. System Status prüfen
    check_system_status()
    
    # 2. Prozesse beenden
    processes_killed = find_and_kill_processes()
    
    # 3. Temp Files aufräumen
    cleanup_temp_files()
    
    # 4. Final Status
    print("\n" + "=" * 50)
    print("🎯 CLEANUP RESULTS")
    print("=" * 50)
    
    if processes_killed:
        print("✅ Blockierende Prozesse wurden beendet")
        print("🚀 Lesson Completion kann jetzt starten")
    else:
        print("ℹ️ Keine blockierenden Prozesse gefunden")
        print("🚀 System ist bereit für Lesson Completion")
    
    print("\n📝 Nächster Schritt:")
    print("   python3 masterschool_manual_login_guide.py")
    print("   python3 masterschool_lesson_completion_final.py")

if __name__ == "__main__":
    main()
