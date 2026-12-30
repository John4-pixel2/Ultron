"""
📊 Wave Monitoring Knowledge Integration

Extends WaveBasedMonitor with persistent knowledge storage.
Tracks metrics, patterns, and learning over time.
"""

import json
import time
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from collections import deque


@dataclass
class WaveMetrics:
    """Metrics for a single wave."""
    wave_number: int
    start_time: str
    end_time: str
    duration_seconds: float
    files_processed: int
    issues_found: int
    issues_fixed: int
    phase_times: Dict[str, float]
    cpu_usage: float
    memory_usage: float


@dataclass
class WavePattern:
    """Detected pattern across waves."""
    pattern_type: str
    description: str
    frequency: int
    first_seen: str
    last_seen: str
    affected_files: List[str]
    severity: str


class WaveKnowledgeBase:
    """
    Knowledge base for WaveBasedMonitor.
    
    Stores:
    - Historical wave metrics
    - Detected patterns
    - Performance trends
    - Learning data
    """
    
    def __init__(self, project_root: Path, max_history: int = 1000):
        self.project_root = project_root
        self.max_history = max_history
        self.kb_dir = project_root / ".unified_knowledge" / "wave_monitoring"
        self.kb_dir.mkdir(parents=True, exist_ok=True)
        
        self.metrics_file = self.kb_dir / "wave_metrics.jsonl"
        self.patterns_file = self.kb_dir / "wave_patterns.json"
        self.summary_file = self.kb_dir / "monitoring_summary.json"
        
        self._metrics_buffer: deque = deque(maxlen=100)
        self._last_flush = time.time()
    
    def record_wave(self, metrics: WaveMetrics):
        """Record metrics from a completed wave."""
        self._metrics_buffer.append(metrics)
        
        # Auto-flush every 10 waves or 60 seconds
        if len(self._metrics_buffer) >= 10 or (time.time() - self._last_flush) > 60:
            self._flush_metrics()
    
    def _flush_metrics(self):
        """Flush buffered metrics to disk."""
        if not self._metrics_buffer:
            return
        
        with open(self.metrics_file, 'a') as f:
            for metric in self._metrics_buffer:
                f.write(json.dumps(asdict(metric)) + '\n')
        
        self._metrics_buffer.clear()
        self._last_flush = time.time()
    
    def detect_patterns(self, recent_waves: int = 10) -> List[WavePattern]:
        """Analyze recent waves for patterns."""
        patterns = []
        
        # Load recent metrics
        recent_metrics = self._load_recent_metrics(recent_waves)
        
        if not recent_metrics:
            return patterns
        
        # Pattern 1: Consistent issues in same files
        file_issues = {}
        for metric in recent_metrics:
            if metric.issues_found > 0:
                # This would need actual file data from the wave
                pass
        
        # Pattern 2: Performance degradation
        if len(recent_metrics) >= 3:
            durations = [m.duration_seconds for m in recent_metrics]
            avg_duration = sum(durations) / len(durations)
            
            if durations[-1] > avg_duration * 1.5:
                patterns.append(WavePattern(
                    pattern_type="performance_degradation",
                    description=f"Wave duration increased by {(durations[-1]/avg_duration - 1)*100:.0f}%",
                    frequency=len(recent_metrics),
                    first_seen=recent_metrics[0].start_time,
                    last_seen=recent_metrics[-1].start_time,
                    affected_files=[],
                    severity="medium"
                ))
        
        # Pattern 3: High error rate
        total_issues = sum(m.issues_found for m in recent_metrics)
        total_files = sum(m.files_processed for m in recent_metrics)
        
        if total_files > 0:
            error_rate = total_issues / total_files
            if error_rate > 0.1:  # >10% error rate
                patterns.append(WavePattern(
                    pattern_type="high_error_rate",
                    description=f"Error rate: {error_rate*100:.1f}% over last {len(recent_metrics)} waves",
                    frequency=int(error_rate * 100),
                    first_seen=recent_metrics[0].start_time,
                    last_seen=recent_metrics[-1].start_time,
                    affected_files=[],
                    severity="high" if error_rate > 0.3 else "medium"
                ))
        
        # Save patterns
        self._save_patterns(patterns)
        
        return patterns
    
    def _load_recent_metrics(self, count: int) -> List[WaveMetrics]:
        """Load N most recent metrics."""
        metrics = []
        
        # First check buffer
        for m in list(self._metrics_buffer)[-count:]:
            metrics.append(m)
        
        # Then load from file if needed
        if len(metrics) < count and self.metrics_file.exists():
            remaining = count - len(metrics)
            with open(self.metrics_file, 'r') as f:
                lines = f.readlines()
                for line in lines[-remaining:]:
                    try:
                        data = json.loads(line.strip())
                        metrics.insert(0, WaveMetrics(**data))
                    except:
                        pass
        
        return metrics[-count:]
    
    def _save_patterns(self, patterns: List[WavePattern]):
        """Save detected patterns."""
        existing = []
        if self.patterns_file.exists():
            with open(self.patterns_file, 'r') as f:
                try:
                    existing = json.load(f)
                except:
                    pass
        
        # Merge with existing
        for new_pattern in patterns:
            found = False
            for existing_pattern in existing:
                if existing_pattern.get("pattern_type") == new_pattern.pattern_type:
                    existing_pattern["frequency"] += new_pattern.frequency
                    existing_pattern["last_seen"] = new_pattern.last_seen
                    found = True
                    break
            
            if not found:
                existing.append(asdict(new_pattern))
        
        with open(self.patterns_file, 'w') as f:
            json.dump(existing, f, indent=2)
    
    def get_trend_analysis(self, window_hours: int = 24) -> Dict:
        """Get trend analysis for a time window."""
        since = datetime.now() - timedelta(hours=window_hours)
        
        # Load all metrics in window
        metrics = self._load_metrics_since(since)
        
        if not metrics:
            return {
                "window_hours": window_hours,
                "waves_count": 0,
                "message": "No data for this period"
            }
        
        # Calculate trends
        total_files = sum(m.files_processed for m in metrics)
        total_issues = sum(m.issues_found for m in metrics)
        total_fixed = sum(m.issues_fixed for m in metrics)
        
        avg_duration = sum(m.duration_seconds for m in metrics) / len(metrics)
        
        # Trend direction (improving vs degrading)
        if len(metrics) >= 6:
            half = len(metrics) // 2
            first_half_issues = sum(m.issues_found for m in metrics[:half])
            second_half_issues = sum(m.issues_found for m in metrics[half:])
            
            trend = "improving" if second_half_issues < first_half_issues else "stable" if second_half_issues == first_half_issues else "degrading"
        else:
            trend = "insufficient_data"
        
        return {
            "window_hours": window_hours,
            "waves_count": len(metrics),
            "total_files_processed": total_files,
            "total_issues_found": total_issues,
            "total_issues_fixed": total_fixed,
            "fix_rate": (total_fixed / total_issues * 100) if total_issues > 0 else 0,
            "avg_wave_duration": avg_duration,
            "trend": trend,
            "last_updated": datetime.now().isoformat()
        }
    
    def _load_metrics_since(self, since: datetime) -> List[WaveMetrics]:
        """Load metrics since a given datetime."""
        metrics = []
        
        # Include buffer
        for m in self._metrics_buffer:
            if datetime.fromisoformat(m.start_time) >= since:
                metrics.append(m)
        
        # Load from file
        if self.metrics_file.exists():
            with open(self.metrics_file, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        if datetime.fromisoformat(data["start_time"]) >= since:
                            metrics.append(WaveMetrics(**data))
                    except:
                        pass
        
        return sorted(metrics, key=lambda m: m.start_time)
    
    def get_summary(self) -> Dict:
        """Get complete monitoring summary."""
        trends = self.get_trend_analysis(window_hours=24)
        patterns = self.detect_patterns(recent_waves=20)
        
        summary = {
            "generated_at": datetime.now().isoformat(),
            "knowledge_base_path": str(self.kb_dir),
            "24h_trends": trends,
            "active_patterns": len(patterns),
            "patterns": [asdict(p) for p in patterns],
            "recommendations": self._generate_recommendations(trends, patterns)
        }
        
        # Save summary
        with open(self.summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        return summary
    
    def _generate_recommendations(self, trends: Dict, patterns: List[WavePattern]) -> List[str]:
        """Generate recommendations based on trends and patterns."""
        recommendations = []
        
        if trends.get("trend") == "degrading":
            recommendations.append("⚠️ System health degrading - investigate recent changes")
        
        if trends.get("fix_rate", 100) < 50:
            recommendations.append("🚨 Auto-healing fix rate below 50% - manual review needed")
        
        for pattern in patterns:
            if pattern.severity == "high":
                recommendations.append(f"🔴 High severity pattern detected: {pattern.description}")
            elif pattern.pattern_type == "performance_degradation":
                recommendations.append(f"⚡ Performance issue: {pattern.description}")
        
        if not recommendations:
            recommendations.append("✅ All systems operating normally")
        
        return recommendations


def integrate_with_wave_monitor(project_root: Path) -> WaveKnowledgeBase:
    """
    Integrate knowledge base with existing WaveBasedMonitor.
    
    Usage:
        kb = integrate_with_wave_monitor(Path("."))
        
        # In your wave monitor:
        kb.record_wave(wave_metrics)
        patterns = kb.detect_patterns()
        summary = kb.get_summary()
    """
    kb = WaveKnowledgeBase(project_root)
    
    # Create initial summary if none exists
    if not kb.summary_file.exists():
        kb.get_summary()
    
    print(f"📊 WaveMonitoring Knowledge Base initialized")
    print(f"   Location: {kb.kb_dir}")
    
    return kb


if __name__ == "__main__":
    # Demo
    project_root = Path(__file__).parent.parent.parent
    kb = integrate_with_wave_monitor(project_root)
    
    # Record a demo wave
    demo_wave = WaveMetrics(
        wave_number=1,
        start_time=datetime.now().isoformat(),
        end_time=(datetime.now() + timedelta(seconds=30)).isoformat(),
        duration_seconds=30.0,
        files_processed=10,
        issues_found=2,
        issues_fixed=1,
        phase_times={"discovery": 10.0, "analysis": 15.0, "action": 5.0},
        cpu_usage=25.0,
        memory_usage=100.0
    )
    
    kb.record_wave(demo_wave)
    
    # Get summary
    summary = kb.get_summary()
    
    print("\n📋 Wave Monitoring Summary")
    print("=" * 50)
    print(f"24h Waves: {summary['24h_trends']['waves_count']}")
    print(f"Active Patterns: {summary['active_patterns']}")
    print(f"Recommendations: {len(summary['recommendations'])}")
    for rec in summary['recommendations']:
        print(f"   • {rec}")
