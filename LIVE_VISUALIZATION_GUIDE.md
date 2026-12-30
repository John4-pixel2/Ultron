# 🔴 AQUAL Live Visualization Guide

## Problem gelöst: "Ich sehe keine Visualisierung von aktuell laufenden Prozessen"

### ✅ Was wurde implementiert:

## 1. 🔴 LIVE Activity Stream
**Zeigt in Echtzeit:**
- 🧠 LEARNING - Erkannte Muster mit Confidence-Score
- 🎯 EVOLVING - Generierte Evolution Tasks mit Priorität
- 🚀 ACTING - Supervisor-Aktionen mit Status
- 📊 ANALYZING - Code-Analysen mit Fortschritt
- 🔍 MONITORING - System Health Checks mit Ergebnis

**Beispiel:**
```
16:08:45  🧠 LEARNING  Pattern detected: Validation Failure  🎯 85%
16:08:42  🎯 EVOLVING  Evolution task generated: Fix syntax errors  ⚡ P7
16:08:40  🚀 ACTING    Supervisor executing: unused_imports task  🔄 running
```

## 2. 🔄 LIVE Process Monitor
**Zeigt echte laufende Prozesse:**
- AQUAL Supervisor (PID, CPU, RAM, Uptime)
- Learning Engine (Events verarbeitet)
- Event Bus (Queue-Status)
- Dashboard (Aktuelle Session)

**Datenquelle:** `live_supervisor_monitor.py` - Liest echte System-Prozesse via `psutil`

## 3. 📊 System Performance (LIVE)
**Echte Metriken:**
- CPU Usage (%)
- Memory Usage (%)
- Available RAM (GB)
- Disk Usage (%)

**Live-Chart:** CPU-Verlauf der letzten 20 Sekunden

## 4. 🧠 Learning Status (LIVE)
**Echte Learning-Daten:**
- Events Today (aus `aqual_wisdom.sqlite`)
- Pending Tasks (aus Evolution DB)
- Last Pattern Detected (mit Timestamp)
- Learning Activity Chart (Wochenverlauf)

## 5. 📡 LIVE Activity Stream (REAL DATA)
**Datenquellen:**
- `supervisor.log` - Letzte 10 Supervisor-Aktionen
- `aqual_wisdom.sqlite` - Neueste Learning Events
- `evolution_tasks` - Neu generierte Tasks

**Format:**
```
Zeit      Typ              Nachricht                           Info
16:08:45  🧠 LEARNING     Pattern detected: Slow Operation    🎯 85%
16:08:42  🎯 EVOLVING     Task generated: Optimize caching    ⚡ P7
```

## 6. 🎯 Live Status Indicators
**Drei-Farben-System:**
- 🟢 **ACTIVELY LEARNING** - System lernt gerade
- 🟡 **MONITORING** - System beobachtet
- 🔴 **IDLE** - Keine Aktivität

## 7. 🔄 Auto-Refresh
**Checkbox:** "🔴 Live Auto-Refresh (5s)"
- Aktiviert automatisches Dashboard-Update alle 5 Sekunden
- Zeigt immer aktuelle Daten

---

## 🚀 Wie man es nutzt:

### 1. Dashboard starten:
```bash
streamlit run start_dashboard.py --server.port 8501
```

### 2. Supervisor starten (für echte Daten):
```bash
python src/ai_swarm_supervisor/supervisor.py --autonomous
```

### 3. Live Monitor starten (optional):
```bash
python live_supervisor_monitor.py
```

### 4. Dashboard öffnen:
```
http://localhost:8501
```

### 5. Zur Learning-Seite navigieren:
- Klicke auf "🧠 Learning" in der Sidebar

### 6. Live-Daten aktivieren:
- Aktiviere "🔴 Live Auto-Refresh (5s)" Checkbox
- Dashboard aktualisiert sich automatisch

---

## 📊 Was du jetzt siehst:

### Vorher:
- ❌ Keine Visualisierung laufender Prozesse
- ❌ Keine Live-Aktivitäten
- ❌ Statische Daten
- ❌ Keine Echtzeit-Updates

### Nachher:
- ✅ **Echte laufende Prozesse** mit PID, CPU, RAM
- ✅ **Live Activity Stream** mit Timestamps
- ✅ **Echtzeit System-Metriken** (CPU, RAM, Disk)
- ✅ **Live Learning-Status** aus Datenbank
- ✅ **Auto-Refresh** alle 5 Sekunden
- ✅ **Farbcodierte Status-Indikatoren**
- ✅ **Live-Charts** für CPU und Learning

---

## 🎯 Beispiel Live-Session:

```
🔴 LIVE ACTIVITY STREAM

16:10:23  🧠 LEARNING     Pattern detected: Validation Failure        🎯 85%
16:10:20  🎯 EVOLVING     Task: Fix syntax errors in example_multi... ⚡ P7
16:10:18  🚀 ACTING       Supervisor executing unused_imports         🔄 running
16:10:15  📊 ANALYZING    Code quality analysis                       📊 60%
16:10:12  🔍 MONITORING   Health check completed                      ✅ OK

🔄 LIVE PROCESS MONITOR
Name                Status          CPU     Memory  Uptime
AQUAL Supervisor    🟢 Running     12.3%   45MB    2h 15m
Learning Engine     🟢 Active      3.1%    18MB    2h 15m
Event Bus           🟢 Processing  1.2%    8MB     2h 15m
Dashboard           🟢 Running     5.4%    52MB    15m

📊 System Performance (LIVE)
CPU Usage: 18.5%
Memory Usage: 62.3%
Available RAM: 8.2GB

🧠 Learning Status (LIVE)
Status: Active
Events Today: 3
Pending Tasks: 1
Last Pattern: Slow Operation Detected
Time: 16:08:12
```

---

## 🎉 Ergebnis:

**Du siehst jetzt in Echtzeit:**
1. Was das System **gerade lernt** (Patterns mit Confidence)
2. Welche **Tasks generiert** werden (mit Priorität)
3. Was der **Supervisor ausführt** (mit Status)
4. Welche **Prozesse laufen** (mit Ressourcen)
5. Wie das **System performt** (CPU, RAM, Disk)
6. Wie **intelligent** das System wird (Intelligence Score)

**Das ist echte Live-Visualisierung eines lernenden AI-Systems!** 🚀
