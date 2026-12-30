---
description: i18n-First Development Rules for Multica Dashboard
---

# 🌍 i18n-First Development Guide

## ⚠️ GOLDENE REGEL
**NEVER** Text hardcoden. **ALWAYS** `get_text()` oder `{{t.key}}` verwenden.

## 📝 Workflow für neue Features

### 1. VOR dem Coding:
```
1. Definiere alle UI-Texte
2. Füge zu TEXTS['en'], TEXTS['de'], TEXTS['ru'] hinzu
3. DANN implementiere das Feature
```

### 2. Sprach-Keys Struktur:
```python
# Feature: swarm-nlp
"swarm_nlp_title": "..."        # Haupttitel
"swarm_nlp_subtitle": "..."     # Beschreibung
"swarm_nlp_placeholder": "..."  # Input-Placeholder
"swarm_nlp_execute": "..."      # Button-Text
"swarm_nlp_new": "..."          # Badge

# Feature: knowledge-search
"knowledge_search_title": "..."
"knowledge_search_placeholder": "..."
```

### 3. HTML/JS Template:
```html
<!-- ❌ FALSCH -->
<h3>🧠 Natural Language Swarm Commands</h3>

<!-- ✅ RICHTIG -->
<h3>{{translations[currentLang].swarm_nlp_title}}</h3>
```

### 4. Dashboard Integration:
```javascript
// In generate_dashboard_html():
const t = translations[currentLang];
// Use: t.swarm_nlp_title, t.swarm_nlp_subtitle, etc.
```

## ✅ i18n Checklist (bei jedem Feature)

- [ ] Alle Texte in `app_utils/i18n/texts.py` definiert?
- [ ] Alle 3 Sprachen (EN/DE/RU) vorhanden?
- [ ] Keine hardcoded Strings im HTML?
- [ ] JavaScript verwendet `translations[currentLang].key`?
- [ ] Platzhalter/Beispiele übersetzt?

## 🚨 Beispiel: Swarm NLP (was wir gerade fixen)

### Vorher (FALSCH):
```html
<h3>🧠 Natural Language Swarm Commands</h3>
<p>Type natural commands like "ask analyst to review code"</p>
```

### Nachher (RICHTIG):
```html
<h3>{{t.swarm_nlp_title}}</h3>
<p>{{t.swarm_nlp_subtitle}}</p>
<input placeholder="{{t.swarm_nlp_placeholder}}">
```

## 🔧 Quick-Fix Script

```bash
# Suche nach hardcoded Text im Dashboard:
grep -n "Natural Language" multica_dashboard_final.py
grep -n "Type natural commands" multica_dashboard_final.py

# Diese müssen durch get_text() ersetzt werden!
```

## 📊 Aktueller Status

| Feature | EN | DE | RU | Status |
|---------|----|----|----|--------|
| Dashboard UI | ✅ | ✅ | ✅ | OK |
| QnA Section | ✅ | ✅ | ✅ | OK |
| Swarm NLP | ✅ | ❌ | ❌ | TODO |
| Knowledge Search | ✅ | ❌ | ❌ | TODO |

## 🎯 Next Steps

1. Swarm NLP Texte übersetzen
2. Knowledge Search Texte übersetzen
3. Dashboard Template aktualisieren
4. Test mit DE/RU Sprache
