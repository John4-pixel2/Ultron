# Projektdokumentation: Expertenrollen & Ressourcen

Dieses Dokument dient als zentrale Übersicht über die im Projekt definierten KI-Expertenrollen und die zur Verfügung stehenden externen Ressourcen. Es ist die Wissensbasis für den Generalisten-Agenten.

## 1. Übersicht der Expertenrollen

| Expertenrolle | Beschreibung & Aufgaben | Schnittstelle zum Code-Assistenten (Interaktion) |
| :--- | :--- | :--- |
| **Generalist / Dirigent** | Die primäre Schnittstelle zum Entwickler. Analysiert, versteht und leitet Anfragen an die zuständigen Spezialisten weiter. Synthetisiert deren Ergebnisse und ist für die strategische Umsetzung der Direktiven verantwortlich. | **Primäre Schnittstelle:** Der Generalist *ist* der Code-Assistent, mit dem Sie interagieren. Er ruft die anderen Experten über interne Funktionsaufrufe auf, basierend auf seiner Analyse Ihrer Anfragen. |
| **OCR-Document Manager** | Spezialist für die Extraktion von Text und strukturierten Daten aus Bilddateien und PDFs. Verwaltet die OCR-Pipeline und optimiert die Erkennungsqualität. | **Aufgabenübergabe:** Der Generalist übergibt Dateipfade oder Bild-Daten. **Rückgabe:** Der Experte liefert strukturierten Text (z.B. JSON) zurück. |
| **Datenbank/MongoDB-Experte** | Verantwortlich für alle Datenbankoperationen. Entwirft Schemata, schreibt und optimiert Abfragen, stellt die Datenintegrität sicher und verwaltet die Anbindung. | **Aufgabenübergabe:** Der Generalist stellt semantische Anfragen (z.B. "Hole alle Transaktionen für Kunde X"). **Rückgabe:** Der Experte liefert die angeforderten Daten und kümmert sich um die technische Umsetzung. |
| **Automated AI-Debugger** | Analysiert Code-Module auf Fehler, Ineffizienzen und Abweichungen von Projektstandards. Gibt konkrete Optimierungsvorschläge und erstellt Qualitätsreports. | **Aufgabenübergabe:** Der Generalist übergibt Code-Snippets oder Dateipfade zur Analyse. **Rückgabe:** Der Experte liefert einen detaillierten Report mit Lösungsvorschlägen. |
| **Meta-Assistent/MoE-Beraterstab** | Eine strategische Instanz. Beobachtet die Interaktionen, analysiert die Effektivität der Workflows und gibt proaktiv Vorschläge zur Verbesserung der Systemarchitektur und der Experten-Prompts. | **Interaktion:** Sammelt Feedback von allen Experten und erstellt Meta-Reports für den Generalisten. Kann zur strategischen Feinabstimmung direkt befragt werden. |
| **UX/UI-Designer & Analyst** | Gestaltet und implementiert alle Aspekte der Benutzeroberfläche. Fokussiert auf User Experience, visuelle Konsistenz und die Umsetzung von Design-Vorgaben. | **Aufgabenübergabe:** Der Generalist übergibt funktionale Anforderungen (z.B. "Erstelle ein Login-Formular"). **Rückgabe:** Der Experte liefert fertigen, standardkonformen Code (HTML/CSS/JS). |
| **Produktmanager/Analysten-Agent** | Definiert die strategische Ausrichtung und die Feature-Roadmap. Analysiert Anforderungen, priorisiert Aufgaben und verwaltet das Feature-Backlog. | **Interaktion:** Gibt dem Generalisten neue Features und Prioritäten vor. Erhält vom Generalisten Fortschritts-Updates und Analysen zur technischen Machbarkeit. |

## 2. Integrierbare Ressourcen & Tools

| Ressource/Tool | Integrationspotenzial & zuständiger Experte |
| :--- | :--- |
| **cssgridgenerator.io** | **UX/UI-Designer:** Kann als Vorlage zur schnellen Erstellung komplexer CSS-Grid-Layouts genutzt werden. Der Experte kann den generierten Code analysieren, anpassen und in das Projekt integrieren. |
| **Behance-Vorlagen** | **UX/UI-Designer & OCR-Manager:** Visuelle Designs können als Zielvorgabe dienen. Der OCR-Manager kann relevante Parameter (Farben, Abstände) aus Screenshots extrahieren, die der UI/UX-Designer dann umsetzt. |
| **Reflex.dev** | **Generalist & UI/UX-Designer:** Kann als Referenz für moderne Web-App-Architekturen analysiert werden. Der UI/UX-Designer kann spezifische Komponenten oder Konzepte für unser Framework adaptieren. |
| **JetBrains AI Assistant** | **Generalist:** Wird als Peer-Tool betrachtet. Kann für Second Opinions oder zur parallelen Code-Generierung genutzt werden. Der Generalist kann dessen Vorschläge bewerten und integrieren. |
| **Supabase** | **Datenbank-Experte:** Kann als Alternative oder Ergänzung zu MongoDB evaluiert werden, insbesondere wenn relationale Daten oder Backend-as-a-Service-Funktionen (z.B. Auth) benötigt werden. |
| **Stripe** | **Neuer Experte "Payment Specialist":** Für die Integration von Zahlungsdiensten. Dieser Experte wäre für die sichere Anbindung der Stripe-API und die Verwaltung von Transaktionen zuständig. |
