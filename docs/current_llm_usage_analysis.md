# Current LLM Usage Analysis

## Aktuelle Konfiguration (Stand: 2026-07-07)

### Genutzte Provider

**Aktiv: Groq (via simple_groq_client)**
- **Status**: ✅ Funktioniert
- **API Key**: Nicht in .env gesetzt (placeholder "your-groq-api-key")
- **Provider**: SIMPLE_GROQ (direkter API-Zugriff ohne Groq-Package)
- **Modell**: llama-3.3-70b-versatile
- **Tier**: Wahrscheinlich Free Tier (6.0M tokens/month)

**Verfügbar aber nicht aktiv:**
- **FreeLLMAPI**: API Key gesetzt, aber Server nicht läuft (localhost:3001)
- **OpenRouter**: API Key nicht gesetzt (placeholder)

### Token-Power Übersicht

| Provider | Aktive Nutzung | Free Tier | Paid Tier | Status |
|----------|----------------|-----------|-----------|--------|
| **Groq** | ✅ Ja | 6.0M tokens | 15.0M tokens | Aktiv |
| **FreeLLMAPI** | ❌ Nein | ~1.7B tokens | - | Server offline |
| **OpenRouter** | ❌ Nein | 21+ free models | Pay-per-use | Key nicht gesetzt |

### Aktuelle Token-Kapazität

**Current Setup (Groq Free Tier):**
- **Kapazität**: 6.0M tokens/month
- **Kosten**: $0
- **Modelle**: Llama 3.3 70B, Qwen3 Coder, Nemotron 120B, etc.
- **Limit**: Rate limits bei hoher Nutzung

**Potentielle Kapazität (FreeLLMAPI):**
- **Kapazität**: ~1.7B tokens/month (16+ Provider)
- **Kosten**: $0
- **Modelle**: 21+ verschiedene Modelle
- **Vorteil**: Deutlich höhere Kapazität
- **Nachteil**: Server muss laufen, weniger Kontrolle

## "Limited Free but Powerful" Modelle

### Strategische Modelle für wichtige Aufgaben

| Modell | Provider | Free Limit | Stärke | Einsatz für |
|--------|----------|------------|--------|-------------|
| **Nex-N2-Pro** | OpenRouter | Free tier verfügbar | Agentic Thinking, 397B MoE | Architekt, komplexe Planung |
| **GPT-4.1** | GitHub Models | Begrenzt kostenlos | State-of-the-art | Kritische Entscheidungen |
| **GPT-4o** | GitHub Models | Begrenzt kostenlos | Multimodal | Vision + Text Aufgaben |
| **Nemotron 120B** | Groq | 6.0M tokens | Large reasoning | Komplexe Analyse |
| **Qwen3-Next 80B** | Groq | 6.0M tokens | Balanced | General purpose |

### Empfehlung für "Wichtige Dinge"

**Tier 1: Kritisch (Nur für wichtige Aufgaben)**
- **Nex-N2-Pro** (OpenRouter): Beste agentic capabilities
  - Verwendung: ArchitectAgent, komplexe strategische Entscheidungen
  - Limit: Free tier nutzen, bei Bedarf paid ($0.50/$2.50 per 1M)
  - Grund: 262k context, Agentic Thinking, SWE-Bench Pro 58.8

**Tier 2: Wichtig (Häufige wichtige Aufgaben)**
- **Nemotron 120B** (Groq): Large reasoning
  - Verwendung: ReflectiveAnalyzerAgent, komplexe Analyse
  - Limit: 6.0M free tokens/month
  - Grund: 120B parameters, starke reasoning capabilities

**Tier 3: Standard (Tägliche Aufgaben)**
- **Llama 3.3 70B** (Groq): Balanced
  - Verwendung: TruthValidatorAgent, DeveloperAI
  - Limit: 6.0M free tokens/month
  - Grund: Gute Balance Qualität/Geschwindigkeit

**Tier 4: Speed (Schnelle Aufgaben)**
- **Llama 3.1 8B Instant** (Groq): Ultra-fast
  - Verwendung: TriageAgent, schnelle Klassifikation
  - Limit: 15.0M paid tokens (oder Liquid LFM 1.2B free)
  - Grund: Geschwindigkeit > Qualität

## Token-Budget-Allocation Strategie

### Option A: Aktuell (Groq Only)
- **Gesamt**: 6.0M tokens/month
- **Kosten**: $0
- **Risiko**: Rate limits bei hoher Nutzung
- **Empfehlung**: Für Entwicklung OK, für Produktion zu wenig

### Option B: FreeLLMAPI (Empfohlen)
- **Gesamt**: ~1.7B tokens/month
- **Kosten**: $0
- **Vorteil**: Massive Kapazität, diverse Modelle
- **Nachteil**: Server muss laufen, weniger Kontrolle
- **Empfehlung**: Für Produktion ideal

### Option C: Hybrid (Strategisch)
- **Gesamt**: 6.0M (Groq) + ~1.7B (FreeLLMAPI) = ~1.706B tokens/month
- **Kosten**: $0
- **Strategie**:
  - Groq für kritische Aufgaben (Architect, Validator)
  - FreeLLMAPI für Bulk-Aufgaben (Developer, Auditor)
- **Empfehlung**: Beste Balance

### Option D: Premium (Maximale Qualität)
- **Gesamt**: 6.0M (Groq free) + 15.0M (Groq paid) + OpenRouter (pay-per-use)
- **Kosten**: ~$50-100/month (abhängig von Nutzung)
- **Strategie**:
  - Nex-N2-Pro für Architekt (OpenRouter)
  - Groq paid für speed-kritische Aufgaben
  - Free tiers für Standard-Aufgaben
- **Empfehlung**: Für high-end Anforderungen

## Konkrete Empfehlung

### Für Master Sommelier (Aktuell)

**Sofort (Heute):**
1. ✅ Groq Free Tier nutzen (6.0M tokens)
2. ⚠️ FreeLLMAPI Server starten für zusätzliche Kapazität
3. ⚠️ OpenRouter API Key für Nex-N2-Pro besorgen

**Kurzfristig (Diese Woche):**
1. FreeLLMAPI aktivieren (PREFER_FREE_LLMAPI=true)
2. OpenRouter API Key einrichten
3. ArchitectAgent auf Nex-N2-Pro umstellen

**Mittelfristig (Nächste Woche):**
1. Token-Budget pro Agent implementieren
2. Automatische Fallback-Kette optimieren
3. Cost-Tracking pro Agent aktivieren

### Token-Verteilung (Empfohlen)

```
ArchitectAgent (Nex-N2-Pro):     10% → 170M tokens (kritisch)
ReflectiveAnalyzer (Nemotron):   15% → 255M tokens (wichtig)
TruthValidator (Llama 3.3):      20% → 341M tokens (wichtig)
DeveloperAI (Qwen3 Coder):       25% → 426M tokens (häufig)
CodeAuditor (Qwen3 Coder):       20% → 341M tokens (häufig)
TriageAgent (Liquid LFM):        10% → 170M tokens (speed)
```

## Zusammenfassung

**Aktuelle Situation:**
- ✅ Nutzen nur Groq Free Tier (6.0M tokens)
- ❌ FreeLLMAPI verfügbar aber nicht aktiv
- ❌ OpenRouter nicht konfiguriert

**Potentielle Token-Power:**
- **Aktuell**: 6.0M tokens/month
- **Mit FreeLLMAPI**: ~1.7B tokens/month
- **Mit OpenRouter**: + Nex-N2-Pro (free tier)
- **Gesamtpotential**: ~1.706B tokens/month

**Strategische Modelle für wichtige Dinge:**
1. **Nex-N2-Pro** (OpenRouter): Beste agentic capabilities
2. **Nemotron 120B** (Groq): Large reasoning
3. **GPT-4.1/4o** (GitHub): State-of-the-art (begrenzt)

**Empfehlung:**
- FreeLLMAPI aktivieren für massive Kapazität
- OpenRouter für Nex-N2-Pro (Architect)
- Groq für speed-kritische Aufgaben
- Token-Budget pro Agent implementieren
