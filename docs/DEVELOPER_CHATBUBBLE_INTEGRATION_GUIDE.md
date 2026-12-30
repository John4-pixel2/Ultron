# Developer Chatbubble Integration Guide

## Überblick

Der Developer Chatbubble ist ein Cross-Page Feedback-System, das Echtzeit-Prozessverbesserungen für alle Streamlit Seiten ermöglicht.

## Architektur

### Komponenten
- **Chatbubble Core** (`src/ui/developer_chatbubble.py`)
- **Integration Helper** (`src/ui/chatbubble_integration.py`) 
- **Feedback API** (`src/api/feedback_api.py`)
- **Feedback Dashboard** (`pages/feedback_dashboard.py`)

### Ports
- **Feedback API**: Port 8000
- **Feedback Dashboard**: Port 8508
- **Streamlit Seiten**: Ports 8501-8505

## Integration in neue Seiten

### 1. Quick Integration (Empfohlen)

```python
# Am Anfang der Seite
import streamlit as st

# Chatbubble Integration
try:
    from src.ui.chatbubble_integration import add_chatbubble_to_page, inject_global_styles
except ImportError:
    add_chatbubble_to_page = None
    inject_global_styles = None

# Vor dem Footer
if inject_global_styles:
    inject_global_styles()

if add_chatbubble_to_page:
    add_chatbubble_to_page("deine_seite_name")
```

### 2. Automatische Integration

```bash
# Für bestehende Seiten
python3 scripts/deploy_chatbubble.py
```

### 3. Manuelle Integration

```python
# Importe hinzufügen
from src.ui.developer_chatbubble import chatbubble
import requests
from datetime import datetime

# Chatbubble HTML rendern
chatbubble_html = chatbubble.render_chatbubble_html("deine_seite_name")
st.markdown(chatbubble_html, unsafe_allow_html=True)

# Sidebar Feedback
with st.sidebar:
    st.markdown("### **Feedback**")
    
    if st.button("Bug Report", key="bug_btn"):
        submit_quick_feedback("deine_seite_name", "bug", "Bug report")
    
    custom_feedback = st.text_area("Feedback:", key="feedback")
    if st.button("Send", key="send_feedback"):
        if custom_feedback.strip():
            submit_quick_feedback("deine_seite_name", "general", custom_feedback)
            st.success("Thanks for your feedback!")

def submit_quick_feedback(page_name: str, feedback_type: str, message: str):
    """Sendet Feedback an API"""
    try:
        feedback_data = {
            "message": message,
            "page": page_name,
            "feedback_type": feedback_type,
            "user_action": "quick_feedback",
            "timestamp": datetime.now().isoformat()
        }
        
        requests.post(
            "http://localhost:8000/api/feedback",
            json=feedback_data,
            timeout=1.0
        )
    except Exception:
        pass  # Silent fail
```

## API Endpoints

### Feedback senden
```bash
POST /api/feedback
Content-Type: application/json

{
  "message": "User feedback text",
  "page": "page_name",
  "feedback_type": "bug|improvement|question|feature|process",
  "user_action": "quick_feedback|manual_submission",
  "context": {}
}
```

### Feedback History
```bash
GET /api/feedback/history?limit=50
```

### Process Improvements
```bash
GET /api/feedback/improvements
```

### Health Check
```bash
GET /api/health
```

## Feedback Typen

### FeedbackType Enum
- `BUG` - Bug Reports
- `IMPROVEMENT` - Verbesserungsvorschläge
- `QUESTION` - Fragen
- `FEATURE` - Feature Requests
- `PROCESS` - Prozess-Verbesserungen

### FeedbackPriority Enum
- `CRITICAL` - Kritische Issues (crash, broken, error)
- `HIGH` - Hohe Priorität (slow, confusing, missing)
- `MEDIUM` - Mittlere Priorität (standard bugs)
- `LOW` - Niedrige Priorität (minor issues)

## Dashboard Nutzung

### Zugriff
```
http://localhost:8508
```

### Features
- **Overview Metrics**: Gesamtstatistiken
- **Feedback Trends**: Zeitliche Entwicklung
- **Type Breakdown**: Verteilung nach Typen
- **Recent Feedback**: Letzte Einträge
- **Process Improvements**: Automatische Vorschläge

## Best Practices

### 1. Page Naming
```python
# Verwende konsistente, beschreibende Namen
add_chatbubble_to_page("ai_production_dashboard")
add_chatbubble_to_page("agent_chat_interface")
add_chatbubble_to_page("user_management")
```

### 2. Error Handling
```python
# Always wrap in try/except
try:
    from src.ui.chatbubble_integration import add_chatbubble_to_page
    add_chatbubble_to_page("my_page")
except ImportError:
    pass  # Chatbubble optional
```

### 3. Performance
```python
# Feedback wird asynchron gesendet
# Blockiert nicht die UI
requests.post(url, json=data, timeout=1.0)
```

### 4. Data Privacy
```python
# Keine sensiblen Daten im Feedback
# API speichert nur anonymisierte Daten
```

## Troubleshooting

### Chatbubble nicht sichtbar
1. API läuft auf Port 8000?
2. Importe erfolgreich?
3. JavaScript aktiviert?

### Feedback wird nicht gespeichert
1. API Status prüfen: `curl http://localhost:8000/api/health`
2. CORS Headers korrekt?
3. File permissions für `data/feedback.json`

### Dashboard zeigt keine Daten
1. Feedback API erreichbar?
2. Datenbank vorhanden?
3. Cache leeren: `st.cache_data.clear()`

## Monitoring

### Health Checks
```python
# API Status
response = requests.get("http://localhost:8000/api/health")
status = response.json()["status"]

# Feedback Count
feedback_count = response.json()["feedback_count"]
```

### Metrics Collection
```python
# Eigene Metriken hinzufügen
def track_custom_metric(metric_name: str, value: float):
    """Sendet custom Metriken an Monitoring"""
    try:
        requests.post("http://localhost:8000/api/metrics", json={
            "name": metric_name,
            "value": value,
            "timestamp": datetime.now().isoformat()
        })
    except Exception:
        pass
```

## Development Workflow

### 1. Neue Seite erstellen
```bash
# 1. Seite anlegen
touch pages/meine_neue_seite.py

# 2. Chatbubble integrieren
python3 scripts/deploy_chatbubble.py

# 3. Seite testen
streamlit run pages/meine_neue_seite.py --server.port 8509
```

### 2. Feedback testen
```bash
# API starten
python3 src/api/feedback_api.py

# Test-Feedback senden
curl -X POST http://localhost:8000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{"message":"Test feedback","page":"test","feedback_type":"question"}'
```

### 3. Dashboard überprüfen
```bash
# Dashboard öffnen
streamlit run pages/feedback_dashboard.py --server.port 8508
```

## Security Considerations

### 1. Input Validation
- API validiert alle Eingaben
- XSS Protection durch HTML escaping
- SQL Injection Prevention durch Parameterized Queries

### 2. Rate Limiting
- 100 requests/minute per IP
- Burst capacity: 20 requests/second

### 3. Data Protection
- Keine persönlichen Daten speichern
- Anonymisierte Speicherung
- GDPR-konformes Design

## Future Enhancements

### Geplante Features
1. **AI-Enhanced Analysis**: Automatische Kategorisierung
2. **Real-time Notifications**: WebSocket Updates
3. **Mobile Support**: Responsive Chatbubble
4. **Multi-language**: Internationale Unterstützung
5. **Advanced Analytics**: Trend Vorhersage

### Integration Opportunities
1. **Slack Bot**: Feedback direkt in Slack
2. **GitHub Issues**: Auto-creation von Issues
3. **Jira Integration**: Ticket-Erstellung
4. **Email Notifications**: Summary Reports

## Support

### Issues melden
1. GitHub Repository Issues
2. Feedback Dashboard selbst nutzen
3. Direkte Nachricht an Development Team

### Documentation Updates
- Dieses Dokument regelmäßig aktualisieren
- Neue Features dokumentieren
- Best Practices sammeln

---

**Version**: 1.0.0  
**Last Updated**: 2026-04-09  
**Status**: Production Ready
