"""
Trend-Analyse für Qualitätsmetriken
"""
from datetime import datetime, timedelta

import matplotlib.pyplot as plt
import pandas as pd

from success_tracker.core import SuccessTracker


def analyze_quality_trends(tracker: SuccessTracker, days: int=30):
    """Analysiert Qualitätstrends über Zeit."""
    metrics_to_analyze = ['pylint_score', 'test_coverage', 'security_issues']
    fig, axes = plt.subplots(len(metrics_to_analyze), 1, figsize=(12, 8))
    fig.suptitle('Quality Metrics Trends - PythonProject10', fontsize=16)
    for i, metric_name in enumerate(metrics_to_analyze):
        history = tracker.get_metric_history(metric_name, days)
        if history:
            df = pd.DataFrame([{'timestamp': snapshot.timestamp, 'value': snapshot.value} for snapshot in history])
            axes[i].plot(df['timestamp'], df['value'], marker='o', linewidth=2)
            axes[i].set_title(f'{metric_name.replace('_', ' ').title()}')
            axes[i].grid(True, alpha=0.3)
            axes[i].tick_params(axis='x', rotation=45)
            if len(df) > 1:
                trend = (df['value'].iloc[-1] - df['value'].iloc[0]) / len(df)
                trend_text = f'Trend: {('↗️' if trend > 0 else '↘️')} {trend:.2f}/Tag'
                axes[i].text(0.02, 0.98, trend_text, transform=axes[i].transAxes, verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat'))
    plt.tight_layout()
    plt.savefig('quality_trends.png', dpi=300, bbox_inches='tight')
    plt.show()
    return fig
tracker = SuccessTracker('.')
analyze_quality_trends(tracker, days=30)
