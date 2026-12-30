# Echtzeit Performance & Evolution Monitoring Guide

## 🧬 Evolution Lab Testläufe

### 1. Evolutionary Lab Demo
**Datei**: `swarm/agents/demo_evolution.py`

Zeigt kompletten Evolution-Zyklus:
- Agent-Test auf echten Tasks
- Fehleranalyse und Kategorisierung
- Evolutionäre Verbesserung
- Knowledge Sharing

**Starten**:
```bash
python3 swarm/agents/demo_evolution.py
```

**Zeigt**:
- Agent Fitness Scores
- Mutation History
- Success Rate Evolution
- Knowledge Extraction

### 2. Evolutionary Lab (Live)
**Datei**: `swarm/agents/evolutionary_lab.py`

Vollständiges Evolutionary Agent Laboratory:
- Multi-Agent Population
- Real Trial Execution
- Fitness Tracking
- Cross-Agent Learning

**Verwendung**:
```python
from swarm.agents.evolutionary_lab import EvolutionaryAgentLab, run_evolution_cycle

lab = EvolutionaryAgentLab(base_path=Path(".evolutionary_lab"))
await run_evolution_cycle(lab, num_cycles=10)
```

### 3. Evolution Monitor
**Datei**: `src/ai/evolution_monitor.py`

Periodisches Performance-Monitoring:
- Pattern Learning Tracking
- Solution Application Metrics
- Success Rate Analysis

**Starten**:
```python
from src.ai.evolution_monitor import EvolutionMonitor

monitor = EvolutionMonitor(learning_agent)
await monitor.start_monitoring()  # Läuft alle 3600s
```

## 📊 Performance Dashboards

### 1. Monitoring Dashboard (Streamlit)
**Datei**: `src/monitoring/monitoring_dashboard.py`

Echtzeit-System-Health Dashboard mit:
- System Health Status
- Analytics Charts
- Alerts & Warnings
- Auto-Refresh (10-300s)

**Starten**:
```bash
streamlit run src/monitoring/monitoring_dashboard.py
```

**Features**:
- Feedback API Monitoring
- Dashboard Performance Tracking
- Real-time Metrics
- Interactive Charts

### 2. Performance Dashboard
**Datei**: `src/monitoring/performance_dashboard.py`

Performance-Metriken Integration:
- Component-wise Metrics
- Response Time Tracking
- Memory Usage
- Error Rate Monitoring

**Verwendung**:
```python
from src.monitoring.performance_dashboard import PerformanceDashboard

dashboard = PerformanceDashboard(project_root=Path("."))
dashboard.update_metrics("agent_factory", {
    "avg_response_time_ms": 150,
    "avg_memory_mb": 256,
    "error_rate": 0.01
})
overview = dashboard.get_system_overview()
```

### 3. Wave Monitoring
**Datei**: `src/core/wave_monitoring.py`

Advanced Pattern Monitoring:
- Wave Pattern Detection
- Anomaly Recognition
- Trend Analysis

**Starten**:
```python
from src.core.wave_monitoring import WaveMonitor

monitor = WaveMonitor()
await monitor.start_monitoring()
```

## 🚀 Self-Monitoring Aktivierung

### Automatisches Self-Monitoring
**Datei**: `activate_self_monitoring.py`

Aktiviert alle Monitoring-Systeme:
- Evolution Monitor
- Performance Monitor
- Wave Monitor
- Health Checks

**Starten**:
```bash
python3 activate_self_monitoring.py
```

## 📈 Live Metrics Files

### Metrics Storage
- `.mission_data/live_metrics.json` - Live Performance Metrics
- `.evolutionary_lab/trials/` - Evolution Trial Results
- `.evolutionary_lab/population/` - Agent Population Data
- `.evolutionary_lab/learnings/` - Extracted Knowledge

### Evolution History
- `evolution_history.json` - Complete Evolution History
- `evolution_goals.json` - Current Evolution Goals
- `evolution_roadmap.json` - Evolution Roadmap

## 🎯 Empfohlene Testläufe

### Quick Performance Check
```bash
# 1. Evolution Demo (5 min)
python3 swarm/agents/demo_evolution.py

# 2. Self-Monitoring starten
python3 activate_self_monitoring.py

# 3. Dashboard öffnen
streamlit run src/monitoring/monitoring_dashboard.py
```

### Full Evolution Cycle
```bash
# Evolutionary Lab mit mehreren Zyklen
python3 -c "
import asyncio
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()))
from swarm.agents.evolutionary_lab import EvolutionaryAgentLab, run_evolution_cycle

lab = EvolutionaryAgentLab(base_path=Path('.evolutionary_lab'))
asyncio.run(run_evolution_cycle(lab, num_cycles=10))
"
```

### Real-time Monitoring
```bash
# Terminal 1: Self-Monitoring
python3 activate_self_monitoring.py

# Terminal 2: Dashboard
streamlit run src/monitoring/monitoring_dashboard.py

# Terminal 3: Evolution Lab
python3 swarm/agents/demo_evolution.py
```

## 📊 Key Metrics

### Evolution Metrics
- **Fitness Score**: 0.0-1.0 (Agent Performance)
- **Success Rate**: Trial Success Percentage
- **Evolution Velocity**: Speed of Improvement
- **Mutation Count**: Number of Applied Mutations

### Performance Metrics
- **Response Time**: Average Response Time (ms)
- **Memory Usage**: Average Memory Consumption (MB)
- **Error Rate**: Failure Percentage
- **Throughput**: Requests per Second

### System Health
- **Healthy Components**: Working Components
- **Warning Components**: Degraded Performance
- **Critical Components**: Failed Components

## 🔧 Konfiguration

### Monitoring Config
**Datei**: `config/monitoring.json`

Anpassbare Parameter:
- Refresh Intervals
- Alert Thresholds
- Metric Retention
- Log Levels

### Evolution Config
**Datei**: `evolution_roadmap.json`

Evolution-Parameter:
- Mutation Rates
- Fitness Functions
- Selection Criteria
- Population Size

## 💡 Tipps

1. **Starte mit Demo**: `demo_evolution.py` für schnellen Überblick
2. **Dashboard parallel**: Monitoring Dashboard während Evolution laufen lassen
3. **Metrics analysieren**: `.mission_data/live_metrics.json` für detaillierte Daten
4. **Evolution History**: `evolution_history.json` für langfristige Trends
5. **Self-Monitoring**: Für kontinuierliche Überwachung aktivieren

## 🚨 Alerts & Warnings

Das System generiert automatisch Alerts bei:
- Performance Degradation (>2000ms response time)
- High Error Rates (>5%)
- Evolution Stagnation (keine Verbesserung nach 5 Zyklen)
- Component Failures

Alerts werden im Dashboard angezeigt und in Log-Dateien gespeichert.
