"""
Automatisierte Überwachung des Projektstatus.

Dieses Skript liest den zentralen `project_status.json`-Bericht,
der vom `run_ai_debugger.py`-Skript generiert wird, und prüft
periodisch auf kritische Probleme wie Testfehlschläge oder einen
niedrigen Pylint-Score.
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import schedule

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

def run_quality_check():
    """Liest den Projektstatus und gibt eine Zusammenfassung aus."""
    print(f'🕐 {datetime.now()}: Quality Check durchgeführt')
    status_file = PROJECT_ROOT / 'project_status.json'
    if not status_file.exists():
        print('  - 🟡 Status: `project_status.json` nicht gefunden. Führe `run_ai_debugger.py` aus, um einen Bericht zu erstellen.')
        return
    try:
        with open(status_file, 'r', encoding='utf-8') as f:
            status_data = json.load(f)
        pylint_score = status_data.get('pylint_score', 0.0)
        tests_passed = status_data.get('functional_tests_passed', False)
        failed_tests = status_data.get('failures', [])
        print(f'  - 📊 Pylint Score: {pylint_score:.2f}/10.0')
        print(f'  - ✅ Funktionale Tests bestanden: {('Ja' if tests_passed else 'NEIN')}')
        if not tests_passed and failed_tests:
            print(f'  - 🚨 KRITISCHER ALERT: {len(failed_tests)} Test(s) fehlgeschlagen!')
            for failure in failed_tests[:2]:
                print(f'    - Test: {failure.get('test_name')}')
                print(f'    - Datei: {failure.get('source_file')}')
        if pylint_score < 8.0:
            print(f'  - ⚠️ WARNUNG: Pylint-Score ist unter 8.0 gefallen.')
    except (json.JSONDecodeError, KeyError) as e:
        print(f'  - 🔴 FEHLER: Konnte `project_status.json` nicht analysieren. Datei könnte korrupt sein. Details: {e}')
schedule.every(1).hour.do(run_quality_check)
print('🔄 Automatische Überwachung gestartet...')
print('📅 Nächster Check in einer Stunde.')
while True:
    schedule.run_pending()
    time.sleep(60)
