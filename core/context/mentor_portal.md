[THEMA: Mentor-Portal & Gateway]
- Ultron-Gateway (gateway.py + mentor_portal.py, Port 8010): `/` Willkommensseite (DE/EN), `/agb` Nutzungsbedingungen & Datenschutz (DE maßgeblich docs/MENTOR_NUTZUNGSBEDINGUNGEN.md, EN docs/MENTOR_TERMS_EN.md), `/mentor` Mentor-Chat, `/chat` alte Token-Chatseite, `/health`; `/ask` direkt, `/dialog` fragt vorher die Sommelier-KB.
- Sprachen DE/EN per `?lang=de|en`, Cookie `ultron_portal_lang` oder Accept-Language (Default de); Sprachumschalter in der Top-Navigation.
- Login: persönliche Accounts in config/mentors.json (PBKDF2, chmod 600, gitignored) + Pflicht-Häkchen für die AGB. Jede Zustimmung wird mit UTC-Zeit, Sprache, Version, SHA-256, Datei, IP, User-Agent in logs/mentor/agb_acceptances.jsonl protokolliert.
- Session: HMAC-signiertes HttpOnly-Cookie `ultron_mentor_session` (SameSite=Strict, 12 h); Login-Rate-Limit 8 Fehlversuche / 10 min; Gateway-Rate-Limit 30 RPM/IP. Logout: POST /mentor/logout.
- Mentor wird als „Master <Anzeigename>“ begrüßt/angesprochen (ohne Namen nur „Master“); CLI: `mentor_portal.py name <user> "Vorname Nachname"`. Mentor-Chats loggen als client=mentor:<name>.
- `/ask` und `/dialog` akzeptieren Gateway-Token (X-Ultron-Token; Datei config/gateway_token, chmod 600, gitignored, oder Env ULTRON_GATEWAY_TOKEN) ODER Mentor-Session-Cookie. Keine Tokens/Passwörter ausgeben.
- Einladung: config/mentor_invite.txt (chmod 600, gitignored) mit URL, Benutzername und Initialpasswort — getrennt vom Chat übergeben, niemals committen/ausgeben.
- Tailscale (tailnet-only, Serve aktiv): https://macbook-air-von-johannes.tailac9062.ts.net/ → 127.0.0.1:8010 (Portal); :8444 → 127.0.0.1:8501 (Dashboard). Offen: Mentor-Gerät ins Tailnet einladen (Tailscale Admin); Mentor braucht Tailscale + Login.
- Vor Versand: Platzhalter [Vollname], [Anschrift], [E-Mail] in beiden AGB-Fassungen ersetzen; Entwurf ist kein Rechtsrat, ggf. anwaltlich prüfen.
