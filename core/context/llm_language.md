[THEMA: LLM-Fallback & Sprache]
- LLM-Schutz: 429-Cooldown 45 s — gedrosselte Pool-Modelle werden übersprungen; Fallback-Kette OpenRouter-Pool (`auto` → `gpt-oss-120b` → `nemotron`) → Ollama lokal (`gemma3:1b`, :11434). FreeLLMAPI-Pool läuft auf :3001; keine kostenpflichtigen API-Keys.
- Das kleine lokale Modell kann bei langen deutschen Sätzen halluzinieren/refusen — dann kurz neu formulieren oder Gateway/Dashboard nutzen.
- STT: faster-whisper `base` (CPU int8), `stt_language: auto` in operator_ultron/config/api_keys.json → erkennt Deutsch, Russisch, Englisch automatisch.
- LLM: Prompt-Regel „Antworte in der Sprache der letzten Boss-Nachricht“ → Deutsch/Russisch/Englisch. Mentor-Sessions beantworten in der Mentorsprache (DE/EN per lang/Cookie/Header).
- TTS: EdgeTTS mit Sprach-Routing in operator_ultron/core/tts.py (`resolve_voice_for_text`): Deutsch → de-DE-ConradNeural, Russisch → ru-RU-DmitryNeural, Hindi → hi-IN-MadhurNeural; bei weiblicher Standardstimme Katja/Svetlana/Swara. MCU-Voice-Warp bleibt aktiv.
