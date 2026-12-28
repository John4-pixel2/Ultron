"""Shared command legend for the Gateway chat page and the Ultron HUD overlay."""
from __future__ import annotations

LEGEND_SECTIONS: list[tuple[str, list[str]]] = [
    (
        "💬 In diesem Chat (Gateway)",
        [
            '<span class="say">Frage eintippen</span> → Standardfrage (intern <code>/ask</code>): Antwort aus Projekt-Map + passenden Themen.',
            '<span class="say">Häkchen „Master Sommelier befragen“</span> → intern <code>/dialog</code>: Master Sommelier wird zusätzlich befragt.',
        ],
    ),
    (
        "🖥️ Ultron HUD (sprechen / tippen)",
        [
            '<span class="say">„Hey Jarvis“</span> → Wake-Word, nur wenn <code>🎙 WAKE WORD: ON</code>; schläft nach 2 Min Stille. Buttons <code>😴 SLEEP NOW</code> / <code>👂 WAKE NOW</code>.',
            '<span class="say">„Frag den Master Sommelier …“</span> → Projektwissen (Tool <code>sommelier_ask</code>).',
            '<span class="say">„Erstelle einen Swarm für …“</span>, <span class="say">„/swarm …“</span>, <span class="say">„/ask Sommelier …“</span> → Tool <code>sommelier_swarm</code>.',
            '<span class="say">„Zeig offene Freigaben“</span>, <span class="say">„Genehmige/Lehne ab &lt;ID oder Titel&gt;“</span> → Freigaben; Ausführung nur mit HUD-Bestätigung.',
            '<span class="say">„Coding-Modus“</span>, <span class="say">„Gaming-Modus“</span>, <span class="say">„Study-/Research-Modus“</span>, <span class="say">„Cyber-Audit-Modus“</span>, <span class="say">„Chill-Modus“</span>, <span class="say">„Video-Editing-Setup“</span> → Workspace-Matrix.',
            '<span class="say">„Protocol lockdown / code / cinema / gaming / night“</span> → Makro-Protokolle (<code>macro_protocol</code>).',
            '<span class="say">„Prüf, ob Master Sommelier, FreeLLM und Ollama laufen“</span> → Backend-Status (<code>sommelier_backend_status</code>).',
            'Alle weiteren Tools (Browser, Shell, Dateien, System, Netzwerk …) per natürlicher Sprache; destruktive Schritte fragen im HUD nach.',
        ],
    ),
    (
        "📱 Telegram (Remote)",
        [
            '<code>/help</code> <code>/status</code> <code>/screen</code> <code>/camera</code> <code>/lock</code> <code>/speed</code> <code>/network</code>',
            '<code>/purge</code> → Bestätigung im HUD erforderlich; <code>/protocol &lt;name&gt;</code> (lockdown, code, gaming, night), <code>/sfx &lt;sound&gt;</code>',
            'Alternativ jeder natürliche Befehl (z. B. „Öffne Chrome und suche …“).',
        ],
    ),
    (
        "🧰 Tool-Katalog — God-Tier &amp; Workspace",
        [
            '<code>self_evolution</code> — „Erstelle ein neues Tool für …“ (Code wird erzeugt, geprüft und hot-geloadet; Bestätigung)',
            '<code>chronos_predictive</code> — „Status-Briefing“ / „Overdrive-Modus“ (Kontext, Gaming/Render-Boost, Müdigkeits-Watchdog)',
            '<code>gesture_control</code> — „Aktiviere Gestensteuerung“ (OpenCV-Handtracking: start/stop/status)',
            '<code>cerebro_memory</code> — „Erinnere dich an …“ / „Recall …“ (semantischer Wissensgraph)',
            '<code>iot_overlord</code> — „Raumlicht auf Crimson / Cyan / Amber / Stealth / Daylight“',
            '<code>voice_matrix</code> — „Teste die Ultron-Stimme“ / „Voice-Warp auf 70 %“',
            '<code>workspace_matrix</code> — „Coding-Modus“, „Gaming-Modus“, „Study-/Research-Modus“, „Cyber-Audit-Modus“, „Chill-Modus“, „Video-Editing-Setup“',
            '<code>war_room</code> — „War-Room-Layout auf allen Monitoren“',
            '<code>desktop_control</code> — „Desktop aufräumen“ / „Wallpaper setzen“ / „Desktop-Statistik“',
            '<code>macro_protocol</code> — „Protocol lockdown / stealth / code / focus / cinema / media / gaming / boost / night / sleep“ (eigene Protokolle möglich)',
        ],
    ),
    (
        "🛡️ Cyber, Sentry &amp; Defense",
        [
            '<code>network_auditor</code> — „Netzwerk-Audit: offene Ports, Verbindungen, SSL/TLS, DNS“',
            '<code>network_scanner</code> — „LAN scannen“ / „Speedtest“ / „Wi-Fi-Diagnose“',
            '<code>airspace_sentinel</code> — „Bluetooth-Geräte in der Nähe scannen“',
            '<code>sentry_protocol</code> — „Sentry aktivieren“ (Webcam-Bewegung, Warnungen, Telegram-Alert) / status/disarm',
            '<code>biometric_sentinel</code> — „Gesicht verifizieren“ / „Face ID enroll“ (Intruder-Lockout)',
            '<code>purge_protocol</code> — „Temp-Dateien prüfen/löschen“ (scan = read-only, purge = Bestätigung)',
        ],
    ),
    (
        "🖱️ Automation, Shell &amp; System",
        [
            '<code>ghost_pilot</code> — „Ghost Pilot: klicke/tippe …“ (autonome Maus/Tastatur)',
            '<code>computer_control</code> — „Klicke …“, „Tippe …“, „Screenshot“, „Hotkey …“',
            '<code>computer_settings</code> — „Lautstärke auf 50 %“, „Helligkeit …“, „WLAN an/aus“, „Fenster …“',
            '<code>system_command</code> — „Führe Befehl aus: …“ (Shell/PowerShell/Bash; immer HUD-Bestätigung)',
            '<code>system_utility</code> — „Sperre den Mac“, „Battery-Status“, „Netzwerk-IP“, „Recycle Bin leeren“',
            '<code>process_manager</code> — „Zeig laufende Prozesse“ / „Beende App …“',
            '<code>clipboard_control</code> — „Was ist in der Zwischenablage?“ / „Kopiere …“ / „Leere Clipboard“',
        ],
    ),
    (
        "🧑‍💻 DevOps, Code, Test &amp; QnA",
        [
            '<code>sommelier_ask</code> — „Frag den Master Sommelier …“ (Pflicht zuerst bei Projekt-/QnA-/Test-/Doku-Fragen)',
            '<code>sommelier_swarm</code> — „Erstelle einen Swarm für …“, „/swarm …“, „/ask Sommelier …“ (Bestätigung)',
            '<code>sommelier_backend_status</code> — „Laufen Master Sommelier, FreeLLM und Ollama?“',
            '<code>sommelier_approval</code> — „Zeig offene Freigaben“ / „Genehmige &lt;ID/Titel&gt;“ / „Lehne ab …“ (HUD-Bestätigung)',
            '<code>code_helper</code> — „Erkläre/optimiere Datei …“, „Repariere Fehler …“, „Führe Code aus“',
            '<code>dev_agent</code> — „Baue ein Projekt für …“ (mehrere Dateien, Deps, Tests; Bestätigung)',
            '<code>git_sentinel</code> — „Git-Status/Diff“, „Commit …“, „Push …“ (Deploy nur nach Bestätigung)',
            '<code>workspace_recall</code> — „Recherchiere frühere Befehle/Notizen/Code-Snippets“',
            '<code>cloud_watchtower</code> — „Prüf Server/Endpoints/GitHub-Status“',
            '<code>reminder</code> / <code>quick_timer</code> — „Erinnere mich in 10 Min an …“ / „Timer 5 Minuten“',
        ],
    ),
    (
        "🌐 Web, Research &amp; Travel",
        [
            '<code>web_search</code> — „Suche im Web nach …“ / „News zu …“',
            '<code>browser_control</code> — „Öffne URL …“, „Klicke …“, „Fülle Formular …“, „Screenshot der Seite“',
            '<code>web_autopilot</code> — „Recherchiere/vergleiche … im Browser“ (mehrstufig autonom)',
            '<code>bounty_hunter</code> — „Überwache Preis für …“',
            '<code>flight_finder</code> — „Finde Flüge von … nach …“',
            '<code>drone_swarm</code> — „Starte Drohnenschwarm für Recherche zu …“ (parallele Sub-Agenten)',
            '<code>weather_report</code> — „Wie ist das Wetter in …?“',
        ],
    ),
    (
        "👁️ Vision, Audio, Media &amp; Mobil",
        [
            '<code>screen_mind_read</code> / <code>optical_hud</code> — „Lies meinen Bildschirm“ / „Analysiere den Fehler im aktiven Fenster“',
            '<code>omni_telepathy</code> — „Phone-Status“ / „Clipboard synchronisieren“',
            '<code>audio_matrix</code> — „Spiel SFX repulsor / alarm / bass_drop / sonar“',
            '<code>media_controller</code> — „Play/Pause/Next/Volume“',
            '<code>video_player</code> / <code>youtube_video</code> — „Spiel Video …“ / „Spiel YouTube-Video …“',
            '<code>meeting_scribe</code> — „Meeting aufzeichnen“ / „Stopp und Debrief“',
            '<code>android_bridge</code> — „Android-Geräte prüfen“ / „Screenshot/Mirror“',
            '<code>send_message</code> — „Schick WhatsApp/Telegram an …“ (Bestätigung)',
            '<code>open_app</code> — „Öffne App …“',
            '<code>file_controller</code> / <code>file_processor</code> — „Liste/verschiebe/kopiere Dateien“ (delete mit Bestätigung) / „Fasse PDF/Word zusammen“',
            '<code>game_updater</code> — „Prüfe Steam/Epic-Updates“ (Install/Update mit Bestätigung)',
        ],
    ),
    (
        "🔐 Sicherheitsregeln",
        [
            'Ausführung nur über das Tool-Policy-Gate (<code>allow</code>/<code>confirm</code>/<code>deny</code>), Audit in <code>logs/ultron/tool_audit.jsonl</code>.',
            'Tokens, Passwörter und API-Keys nie in Chats oder Logs; Zugangsdaten liegen lokal in <code>operator_ultron/config/</code> (chmod 600, gitignored).',
        ],
    ),
]


def legend_html() -> str:
    """Return the gateway's <aside class="legend"> block."""
    parts = [
        '<aside class="legend" aria-label="Befehlslegende Ultron">',
        "<h2>Befehlslegende</h2>",
        '<p class="sub">Welchen Modus / welche Funktion du mit welcher Eingabe aktivierst.</p>',
    ]
    for i, (title, items) in enumerate(LEGEND_SECTIONS):
        opened = " open" if i == 0 else ""
        parts.append(f"<details{opened}><summary>{title}</summary>\n<ul>")
        parts.extend(f"<li>{item}</li>" for item in items)
        parts.append("</ul>\n</details>")
    parts.append("</aside>")
    return "\n".join(parts)


def legend_qt_html() -> str:
    """Rich-text HTML for the HUD legend overlay (Qt supports a basic subset)."""
    parts = [
        '<div style="color:#e8e8f0; font-family:Menlo,monospace; font-size:11px;">',
        '<div style="color:#c9a7ff; font-size:13px; font-weight:600; letter-spacing:0.5px;">BEFEHLSLEGENDE</div>',
        '<div style="color:#6b6285; font-size:10px; margin-bottom:6px;">Welchen Modus / welche Funktion du mit welcher Eingabe aktivierst.</div>',
    ]
    for title, items in LEGEND_SECTIONS:
        parts.append(f'<div style="color:#d8c7ff; font-weight:600; margin-top:8px;">{title}</div>')
        parts.append('<ul style="margin:4px 0 0 12px; padding-left:12px;">')
        for item in items:
            line = (
                item.replace('<code>', '<span style="color:#7fd7ff;">')
                .replace("</code>", "</span>")
                .replace('<span class="say">', '<span style="color:#e8e8f0;">')
            )
            parts.append(f'<li style="margin:3px 0; color:#b9b0cc;">{line}</li>')
        parts.append("</ul>")
    parts.append("</div>")
    return "\n".join(parts)
