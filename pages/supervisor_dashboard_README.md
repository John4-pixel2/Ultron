# Supervisor Dashboard - Feature Status & Limitations

**Document:** Dashboard UX Transparency  
**Updated:** 2026-03-31  
**Author:** Verdent Agenten (UI/UX + Psychology + QnA Agent Consensus)

---

## ✅ Features That Work NOW (Live Data)

| Feature | Data Source | Status | Notes |
|---------|-------------|--------|-------|
| **📜 Live Logs** | `logs/wave_monitor_structured.jsonl` | ✅ LIVE | Real Wave logs from last run |
| **📊 Pattern Analysis** | Log analysis (last 100 entries) | ✅ LIVE | Increasing issues, slow waves, repeated errors |
| **📈 Wave Analytics** | Plotly charts from logs | ✅ LIVE | Issues over time, duration trends |
| **📦 Pending Files** | `.wave_monitor_state.json` | ✅ LIVE | Actual Git queue count |
| **🧠 Brain Status** | Log existence check | ✅ LIVE | Supervisor bridge connection + wave count |
| **🔍 System Health** | File/system checks | ✅ LIVE | Git, watchdog, state file availability |

### How Real-Time Stats Work

```python
# Stats are gathered from:
1. .wave_monitor_state.json  → pending_files count
2. logs/wave_monitor_structured.jsonl  → waves_completed, last_wave
3. Path(".git").exists()  → git_available
4. import watchdog  → watcher_available
```

---

## 🚧 Coming Soon (v2.0 Roadmap)

| Feature | Status | ETA | Blockers |
|---------|--------|-----|----------|
| **🤖 Auto-Healing** | 🚧 Planned | v2.0 | Self-Healing Hub needs 10+ error patterns |
| **🔄 Auto-Fix Button** | 🚧 Planned | v2.0 | RLS fix validation required |
| **⚡ Real-time Stats** | 🚧 Planned | v2.0 | Direct WaveBasedMonitor integration (not file-based) |

### Auto-Healing Requirements (Before Implementation)

From `SUPABASE_USAGE_COMPLETE.md`:
- [ ] 10+ wiederholte Fehler für Training
- [ ] Self-Healing Hub stabil läuft  
- [ ] Backup/Restore getestet

---

## 🎨 UX Decisions & Rationale

### 1. Progressive Disclosure Pattern (UI/UX Agent)
**Decision:** Show only what works as "✅ Active", mark future features as "🚧 Coming Soon"

**Why:** Users should immediately know which features are operational vs planned.

### 2. Broken Promise Anti-Pattern Avoidance (QnA Agent)  
**Decision:** Remove all fake "🟢 Online" indicators

**Why:** Hardcoded status creates false security. Better to show "❌ Offline" when no data.

### 3. Dark Pattern Prevention (Psychology Agent)
**Decision:** Transparent "Coming Soon" badges instead of non-functional buttons

**Why:** Non-clickable buttons that look active create frustration. Yellow warning borders signal "not ready yet".

### 4. Trust-First Design (Psychology Agent)
**Decision:** Honest UI > Beautiful UI

**Why:** User trust is more valuable than perfect aesthetics. Transparent communication builds long-term confidence.

---

## 🔧 Technical Architecture

### Data Flow (Current)

```
WaveBasedMonitor
    ↓ writes
logs/wave_monitor_structured.jsonl
    ↓ reads
Supervisor Dashboard (get_monitor_stats())
    ↓ displays
Real-time metrics + System Health
```

### Data Flow (v2.0 Target)

```
WaveBasedMonitor (running process)
    ↓ direct API call
Supervisor Dashboard
    ↓ displays
True real-time metrics (no file polling)
```

---

## 🐛 Known Limitations

### Current Limitations

1. **File-Based Polling**: Stats are read from files, not direct memory
   - *Impact*: 1-5 second delay in status updates
   - *Workaround*: Manual refresh or wait for auto-refresh (5s)

2. **No Active Monitor Detection**: Dashboard can't tell if monitor is currently running
   - *Impact*: Shows last known state, not real-time process status
   - *Workaround*: Check logs timestamp for "last activity"

3. **Watchdog Optional**: File watcher only works if watchdog installed
   - *Impact*: Real-time file changes not captured
   - *Workaround*: Git-based detection still works

### Design Limitations (Intentional)

1. **Auto-Healing Disabled**: "Coming Soon" badge instead of broken button
   - *Rationale*: Broken Promise anti-pattern vermeiden (QnA Agent)

2. **Pending Files shows 0 when empty**: "Queue empty - all caught up!" message
   - *Rationale*: Positive framing for empty state (Psychology Agent)

---

## 📊 Success Metrics

Dashboard is considered "transparent" when:

- [x] No hardcoded "🟢 Online" indicators without data verification
- [x] All non-functional features marked with "🚧 Coming Soon"
- [x] Real data sources documented for each metric
- [x] System Health details available (expandable section)
- [x] UX decision log visible to users

---

## 🚀 Next Steps (v2.0)

1. **Direct Monitor Integration**: Connect dashboard to running WaveBasedMonitor instance
2. **Process Health Check**: Detect if monitor process is alive
3. **Auto-Healing Activation**: Enable when requirements met (10+ patterns)
4. **Real-time WebSocket**: Push updates instead of polling

---

## 📚 Related Documents

- `SUPABASE_USAGE_COMPLETE.md` - v2.0 Roadmap
- `docs/dashboard_ux_roadmap.md` - Implementation plan
- `src/core/wave_monitoring.py` - Monitor implementation
- `.windsurf/workflows/review.md` - Code review workflow

---

**Questions?** Ask the UI/UX Agent or check the Agent Consensus log in `.ai_memory/`
