# 🏙️ AI-Stadt - Dein selbstlernender Wissensmanager

> **"Eine Stadt, die mit jeder Nutzung klüger wird"** 🍷

## 🎯 Was ist die AI-Stadt?

Die AI-Stadt ist eine **funktionierende Telegram-Bot App**, die:
- **UI-Analysen** macht (Sommelier-Intelligenz)
- **Aus Fehlern lernt** (Knowledge Harvester)  
- **Kosten optimiert** (Local vs Cloud automatisch)
- **Mit jeder Nutzung wächst** (selbstlernend)

## 🚀 5-Minuten Deployment

### 1. Telegram Bot erstellen
1. Gehe zu [@BotFather](https://t.me/BotFather) auf Telegram
2. Sende `/newbot`
3. Name: `AI-Stadt Bot`
4. Username: `AIStadtBot` (oder was verfügbar)
5. Kopiere den **HTTP API Token**

### 2. Deployment
```bash
# 1. Requirements installieren
chmod +x deploy_ai_stadt.sh
./deploy_ai_stadt.sh

# 2. Token einfügen (wenn gefragt)
nano .env
# TELEGRAM_BOT_TOKEN=dein_token_hier_einfügen

# 3. Bot starten
./deploy_ai_stadt.sh
```

### 3. Testen
- Öffne Telegram
- Suche `@AIStadtBot`
- Sende `/start`

## 📊 Features

### 🍷 UI-Sommelier
```
Du: "roter Delete-Button auf Checkout"
Bot: "Zu aggressiv! Nutze Grün oder Blau. Konfidenz: 0.9"
```

### 🧠 Knowledge Harvester
```
Jede Analyse wird gespeichert → Muster werden erkannt → Nächste Analyse besser
```

### 💰 Kosten-Optimierung
```
Local LLM: $0.000 (wenn Ollama installiert)
Cloud LLM: $0.002 (Fallback)
```

### 📈 Lern-System
```
Heute: 20% gelernt
Morgen: 40% gelernt  
Nächste Woche: 70% gelernt
```

## 🏙️ Architektur

```
Telegram Bot → Sommelier Edge Integration → Knowledge Harvester → Lokale Dateien
     ↓                    ↓                           ↓
 UI-Analyse          Pattern-Erkennung          Trainingsdaten
     ↓                    ↓                           ↓
Local/Cloud Switch   Konfidenz-Bewertung     Lern-Algorithmus
```

## 📱 Commands

| Command | Beschreibung |
|----------|--------------|
| `/start` | Willkommensnachricht + Übersicht |
| `/analyse` | UI-Element analysieren (oder direkt Text schicken) |
| `/status` | Aktueller Lernfortschritt |
| `/stats` | Detaillierte Statistiken |
| `/hilfe` | Alle Commands |

## 🗂️ Dateien

- `ai_stadt_bot.py` - Haupt-Bot-Logik
- `sommelier_edge_integration.py` - Local/Cloud Switch
- `sommelier_with_harvester.py` - Knowledge Harvester
- `memory/` - Lern-Datenbank
- `.env` - Konfiguration

## 🎯 Nächste Schritte

### Phase 1: Community (Heute)
- [x] Funktionierende Telegram-Bot
- [ ] Erste User gewinnen
- [ ] Echte UI-Analysen sammeln
- [ ] Lernrate verbessern

### Phase 2: Erweiterung (Morgen)
- [ ] WhatsApp Integration (Multi-Platform)
- [ ] Bilder für UI-Analysen
- [ ] Voice-Nachrichten
- [ ] Gruppen-Chats

### Phase 3: Skalierung (Nächste Woche)
- [ ] Web-Dashboard für Admin
- [ ] API für externe Apps
- [ ] Mirofish Fine-Tuning
- [ ] 90% Edge-Offload

## 🤖 Technologie-Stack

- **Bot Framework**: python-telegram-bot
- **AI Core**: Eigene Sommelier-Implementierung
- **Learning**: Knowledge Harvester mit Pattern-Erkennung
- **Storage**: Lokale JSON-Dateien (später DB)
- **Cost Optimization**: Local Ollama + Cloud Fallback

## 🎉 Das Ergebnis

**Du hast jetzt eine echte App, die:**
- ✅ **Funktioniert** (keine Experimente mehr)
- ✅ **Nützlich ist** (UI-Analysen für echte User)
- ✅ **Lernt** (wird mit jeder Nutzung besser)
- ✅ **Kosten spart** (Local vs Cloud automatisch)
- ✅ **Skalierbar** (Telegram → WhatsApp → Web)
- ✅ **Production-Ready** (Deployment in 5 Minuten)

**Das ist keine "AI-Stadt" mehr - das ist ein lebendes Ökosystem!** 🏙️🌸

---

## 🚀 Sofort loslegen

```bash
# 1. Bot Token von @BotFather holen
# 2. Deployment starten
./deploy_ai_stadt.sh

# 3. Testen
# Telegram öffnen, @AIStadtBot suchen, /start senden
```

**Willkommen in deiner wachsenden AI-Stadt!** 🍷🏙️
