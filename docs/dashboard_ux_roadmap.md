# Dashboard UX Transparency Roadmap

**Date:** 2026-03-31  
**Context:** Supervisor Dashboard - Platzhalter durch echte Daten ersetzen  
**Agent Consensus:** UI/UX Agent + Psychology Agent + QnA Agent

---

## ✅ Phase 1: Option A - Coming Soon Badges (COMPLETE)
**Duration:** 5 min | **Status:** ✅ DONE

### Changes Made
- Auto-Healing Status: Hardcoded "🟢 ON" → "🚧 Coming Soon" Badge
- Pending Files: Hardcoded "~1400" → "🚧 Coming Soon" Badge  
- Brain Status: Hardcoded "🟢 Active" → "✅ Active" (Pattern Analysis läuft wirklich)
- UX Note hinzugefügt mit Roadmap-Link

### Agent Decisions Applied
- ✅ Progressive Disclosure Pattern (UI/UX Agent)
- ✅ Broken Promise Anti-Pattern vermieden (QnA Agent)
- ✅ Dark Pattern vermieden (Psychology Agent)

---

## 🔄 Phase 2: Option B - Echte Live-Daten (IN PROGRESS)
**Duration:** 20 min | **Status:** 🔄 PLANNED

### Technical Plan

#### 2.1 Real-time Stats Integration
```python
# Ziel: WaveBasedMonitor.get_wave_stats() verbinden
stats = {
    "waves_completed": int,
    "pending_files": int,  # Echt aus Git-Detector
    "avg_wave_duration_sec": float,
    "supervisor_connected": bool,  # Tatsächliche Verbindung prüfen
    "brain_analysis": dict  # Echte Patterns aus Logs
}
```

#### 2.2 Health Check System
- Verbindung zu `WaveSupervisorBridge` testen
- Supabase Connectivity check
- File-Watcher Status (watchdog available?)
- Git-Detector Status

#### 2.3 Dynamic Metrics
- Pending Files: `len(self._pending_files)` aus Monitor
- Processing Queue: Echtzeit-Anzeige
- Wave History: Live-Daten statt statischer Werte

### Files to Modify
- `pages/supervisor_dashboard.py`: Neue `get_real_time_stats()` Funktion
- `src/core/wave_monitoring.py`: Public API für Dashboard-Stats erweitern

---

## 📝 Phase 3: Option C - Dokumentation (PENDING)
**Duration:** 10 min | **Status:** 📋 PLANNED

### Documentation Tasks
1. **Inline Code Comments**
   - UX Decision Log in `render_healing_status()`
   - Agent Consensus Referenzen

2. **Dashboard README Update**
   - Liste aller Features mit Status (✅ Echt / 🚧 Coming Soon)
   - Architektur-Diagramm

3. **User Guide Section**
   - Was funktioniert JETZT (Live Logs, Pattern Analysis)
   - Was kommt in v2.0 (Auto-Healing, Real-time Stats)

---

## 📊 Feature Status Matrix

| Feature | Current | Target | Status |
|---------|---------|--------|--------|
| Live Logs | ✅ Echt | ✅ Echt | Done |
| Pattern Analysis | ✅ Echt | ✅ Echt | Done |
| Wave Charts | ✅ Echt | ✅ Echt | Done |
| Auto-Healing Status | 🚧 Badge | ✅ Real | Phase 2 |
| Pending Files Count | 🚧 Badge | ✅ Real | Phase 2 |
| System Health | 🚧 Badge | ✅ Real | Phase 2 |
| Auto-Fix Button | 🚧 Badge | ✅ Functional | v2.0 |

---

## 🎯 Success Criteria

- [x] Keine Hardcoded "🟢 Online" Indikatoren mehr
- [x] Transparente Kommunikation über Feature-Status
- [ ] Echte Live-Daten für alle Status-Elemente
- [ ] Dokumentation spiegelt tatsächlichen Zustand wider
- [ ] User-Vertrauen durch Honest UI gewahrt

---

## 🚀 Next Steps

1. **Phase 2 Start:** `WaveBasedMonitor` Stats API erweitern
2. **Phase 2:** Dashboard mit echten Daten verbinden
3. **Phase 3:** README.md aktualisieren
4. **Review:** Agenten prüfen gegen UX-Richtlinien

---

**Agenten Verantwortlich:**
- Frontend Agent: UI Implementierung
- Backend Agent: Stats API
- UI/UX Agent: Design Review
- Psychology Agent: Trust-Validation
