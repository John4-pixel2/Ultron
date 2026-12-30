# 🤖 Master Sommelier Telegram Bot v2

aiogram-based Telegram Bot mit `/swarm study` Integration.

## 🚀 Quick Start

```bash
# 1. Setup
./run_bot_v2.sh

# Oder manuell:
source .venv/bin/activate
pip install aiogram python-dotenv
export TELEGRAM_BOT_TOKEN="your_token"
python3 bots/telegram_sommelier_v2.py
```

## 📝 Bot Befehle

| Befehl | Beschreibung |
|--------|-------------|
| `/start` | Willkommen + Hauptmenü |
| `/swarm` | Swarm Control Panel |
| `/swarm study` | Lern-Session starten |
| `/swarm status` | Skill-Status anzeigen |
| `/brief` | Daily Strategic Brief |
| `/ask [Frage]` | Direkte Frage |

## 🧠 /swarm study Syntax

```
# Quick Start (Defaults)
/swarm study

# Mit Agent
/swarm study learning_agent

# Mit allen Optionen
/swarm study agent:learning_agent focus:debugging depth:deep
```

**Optionen:**
- `agent`: `swarm`, `learning_agent`, `study_engine` (default: `swarm`)
- `focus`: `all`, `debugging`, `security`, `performance` (default: `all`)
- `depth`: `quick`, `standard`, `deep` (default: `standard`)

## 📊 Feedback Collection

```bash
# Demo-Daten hinzufügen
python3 scripts/beta_feedback.py --demo

# Analytics anzeigen
python3 scripts/beta_feedback.py --analytics

# Markdown Report generieren
python3 scripts/beta_feedback.py --report
```

## 🎯 Beta Outreach Templates

### Template 1: Kurz & Direkt

```
🍷 Quick Beta Invite (2 min)

Teste meinen neuen AI-Assistenten:
• /swarm study – AI Lern-Session
• /brief – Daily Briefing
• /ask Python best practices

👉 https://t.me/[DEIN_BOT]

👍 / 👎 Feedback willkommen!
```

### Template 2: Tech-Fokus

```
🤖 Beta: AI Learning System

Mein neuer Bot kann:
• Autonome Lern-Zyklen trigger (/swarm study)
• Collective Intelligence tracken
• Cross-Training Empfehlungen geben

→ https://t.me/[DEIN_BOT]

Teste /swarm study und sag mir:
- Verständlich?
- Nützlich?
- Was fehlt?
```

### Template 3: Persönlich

```
Hey [Name],

ich baue einen AI-Assistenten der sich selbst verbessert – 
wie ein "Master Sommelier" für Code & Systeme.

Kannst du 5 Minuten testen?
1. https://t.me/[DEIN_BOT] öffnen
2. /swarm study schreiben
3. Mir sagen: 👍 hilfreich / 👎 verwirrend

Danke! 🙏
```

## 📁 Dateien

```
bots/
  telegram_sommelier_v2.py      # Main Bot
  
scripts/
  beta_feedback.py              # Feedback System
  
feedback/
  beta_responses.jsonl          # Feedback Daten
  beta_report_YYYYMMDD.md       # Auto-Generated Reports
  
logs/
  telegram_sommelier_v2.log     # Bot Logs
```

## 🔧 Konfiguration

`.env` Datei:
```bash
TELEGRAM_BOT_TOKEN=your_token_here
ADMIN_USER_IDS=your_telegram_id
```

## 🐛 Troubleshooting

**Bot startet nicht:**
- Check: `TELEGRAM_BOT_TOKEN` in `.env`
- Test: `export TELEGRAM_BOT_TOKEN="xxx" && python3 bots/telegram_sommelier_v2.py`

**Study Engine Error:**
- Check: `logs/telegram_sommelier_v2.log`
- Verify: `swarm/agents/study_orchestrator_bridge.py` existiert

**Keine Verbindung zu Telegram:**
- Proxy/Firewall checken
- Token bei @BotFather erneuern
