"""
Kontinuierliche Qualitätsüberwachung
"""
import json
import subprocess
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass
class QualityMetrics:
    timestamp: datetime
    pylint_score: float
    total_issues: int
    critical_issues: int
    files_analyzed: int
    test_coverage: float

class QualityMonitor:
    """Überwacht kontinuierlich die Code-Qualität."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.metrics_file = self.project_path / 'quality_metrics.json'
        self.history: List[QualityMetrics] = []

    def run_quality_check(self) -> QualityMetrics:
        """Führt umfassende Qualitätsprüfung durch."""
        print('🔍 Starte Qualitätsprüfung...')
        pylint_result = self._run_pylint()
        coverage_result = self._run_coverage()
        metrics = QualityMetrics(timestamp=datetime.now(), pylint_score=pylint_result['score'], total_issues=pylint_result['total_issues'], critical_issues=pylint_result['critical_issues'], files_analyzed=pylint_result['files_analyzed'], test_coverage=coverage_result['coverage_percent'])
        self.history.append(metrics)
        self._save_metrics()
        return metrics

    def _run_pylint(self) -> Dict[str, any]:
        """Führt Pylint-Analyse durch."""
        cmd = ['pylint', '--output-format=json', '--score=y', str(self.project_path)]
        result = subprocess.run(cmd, capture_output=True, text=True)
        try:
            issues = json.loads(result.stdout) if result.stdout else []
            score_line = [line for line in result.stderr.split('\n') if 'Your code has been rated at' in line]
            score = 0.0
            if score_line:
                score = float(score_line[0].split()[6].split('/')[0])
            critical_issues = len([issue for issue in issues if issue['type'] == 'error'])
            return {'score': score, 'total_issues': len(issues), 'critical_issues': critical_issues, 'files_analyzed': len(set((issue['path'] for issue in issues)))}
        except Exception as e:
            print(f'Fehler bei Pylint-Analyse: {e}')
            return {'score': 0.0, 'total_issues': 0, 'critical_issues': 0, 'files_analyzed': 0}

    def _run_coverage(self) -> Dict[str, any]:
        """Führt Test-Coverage-Analyse durch."""
        try:
            subprocess.run(['coverage', 'run', '-m', 'pytest'], cwd=self.project_path, capture_output=True)
            result = subprocess.run(['coverage', 'report', '--format=json'], cwd=self.project_path, capture_output=True, text=True)
            if result.returncode == 0:
                coverage_data = json.loads(result.stdout)
                return {'coverage_percent': coverage_data['totals']['percent_covered']}
        except Exception as e:
            print(f'Fehler bei Coverage-Analyse: {e}')
        return {'coverage_percent': 0.0}

    def generate_quality_report(self) -> str:
        """Generiert Qualitätsbericht."""
        if not self.history:
            return 'Keine Qualitätsmetriken verfügbar.'
        latest = self.history[-1]
        report = f'\n# Qualitätsbericht - {latest.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n\n## 📊 Aktuelle Metriken\n- **Pylint-Score:** {latest.pylint_score:.2f}/10.0\n- **Gesamtprobleme:** {latest.total_issues}\n- **Kritische Probleme:** {latest.critical_issues}\n- **Analysierte Dateien:** {latest.files_analyzed}\n- **Test-Coverage:** {latest.test_coverage:.1f}%\n\n## 📈 Trend-Analyse\n'
        if len(self.history) > 1:
            previous = self.history[-2]
            score_change = latest.pylint_score - previous.pylint_score
            issues_change = latest.total_issues - previous.total_issues
            report += f'\n- **Score-Änderung:** {score_change:+.2f}\n- **Problem-Änderung:** {issues_change:+d}\n- **Trend:** {('📈 Verbesserung' if score_change > 0 else '📉 Verschlechterung' if score_change < 0 else '➡️ Stabil')}\n'
        report += '\n## 🎯 Empfehlungen\n'
        if latest.pylint_score < 8.0:
            report += '- ⚠️ Pylint-Score unter 8.0 - Fokus auf kritische Fehler\n'
        if latest.critical_issues > 0:
            report += f'- 🚨 {latest.critical_issues} kritische Probleme sofort beheben\n'
        if latest.test_coverage < 80:
            report += '- 🧪 Test-Coverage unter 80% - mehr Tests schreiben\n'
        return report

    def _save_metrics(self) -> None:
        """Speichert Metriken in JSON-Datei."""
        data = []
        for metric in self.history:
            data.append({'timestamp': metric.timestamp.isoformat(), 'pylint_score': metric.pylint_score, 'total_issues': metric.total_issues, 'critical_issues': metric.critical_issues, 'files_analyzed': metric.files_analyzed, 'test_coverage': metric.test_coverage})
        with open(self.metrics_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
