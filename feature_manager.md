# Context
# — none fetched
# Feature Manager: Zweck und Nutzen
# Der Feature Manager ist ein Konzept, das in der Softwareentwicklung verwendet wird, um Features (Funktionen) dynamisch zu aktivieren, deaktivieren oder zu konfigurieren, ohne den Code neu kompilieren oder deployen zu müssen. In Ihrem Bankingsystem ist der Feature Manager nicht vollständig implementiert, aber es gibt Hinweise darauf in der Logging-Einrichtung.

# Warum ein Feature Manager nützlich ist
# Graduelle Einführung neuer Funktionen:

# Sie können neue Features entwickeln und in der Produktion deaktiviert lassen
# Dann schalten Sie sie für bestimmte Benutzer oder Benutzergruppen frei
# So können Sie Feedback sammeln, bevor Sie das Feature für alle freigeben
# A/B-Testing:

# Verschiedene Versionen einer Funktion für verschiedene Benutzergruppen aktivieren
# Messen, welche Version besser funktioniert
# Notfall-Deaktivierung:

# Wenn ein Feature Probleme verursacht, können Sie es schnell deaktivieren
# Der Rest der Anwendung bleibt funktionsfähig
# Konfigurierbarkeit:

# Anpassung des Verhaltens der Anwendung ohne Code-Änderungen
# Besonders nützlich für verschiedene Umgebungen (Entwicklung, Test, Produktion)
# Wie ein Feature Manager implementiert werden könnte
# In Ihrem Code gibt es einen Kommentar in der setup_logging-Funktion:
# Verwendung:
# logger = setup_logging('feature_manager')
# logger.info('Feature XYZ aktiviert')'''
