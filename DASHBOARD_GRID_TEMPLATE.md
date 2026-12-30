# Prompt Template: Dashboard Grid Layout

## 1. Zielsetzung

Erstellung eines responsiven und robusten CSS-Grid-Layouts, das als Grundlage für das Haupt-Dashboard unserer Banking-Anwendung dient.

## 2. Analyse von https://cssgridgenerator.io/

Der Spezialist hat das Tool analysiert und fasst die Kernfunktionen wie folgt zusammen:

*   **Funktionsweise:** Das Tool bietet eine intuitive, visuelle Oberfläche, um CSS-Grid-Strukturen per Drag-and-Drop zu definieren. Man legt Spalten (Columns) und Zeilen (Rows) fest, definiert deren Größen (in `fr`, `px`, `%` etc.) und bestimmt die Abstände (Gaps).
*   **Wichtigste Features:**
    *   Interaktive Anpassung der Grid-Tracks (Spalten und Zeilen).
    *   Definition von Spalten- und Zeilen-Gaps.
    *   Platzierung von `div`-Elementen innerhalb des Grids zur Simulation von Inhalten.
    *   Automatischer Export des vollständigen HTML- und CSS-Codes.
*   **Fazit:** Das Tool ist exzellent geeignet, um schnell und ohne manuelles Coding ein valides und komplexes Grid-Layout zu prototypen.

## 3. Prompt für den UX/UI-Designer

**An:** UX/UI-Designer & Analyst
**Von:** Generalist
**Aufgabe:** Erstelle auf Basis der folgenden Anforderungen ein Grid-Layout für unser Dashboard mit `https://cssgridgenerator.io/`.

---

### **Anforderungen an das Dashboard-Grid**

Der Kontext ist eine moderne Banking-App. Das Layout muss klar, übersichtlich und funktional sein. Wir benötigen folgende Hauptbereiche:

1.  **Header-Bereich (oben):** Soll sich über die gesamte Breite erstrecken. Dient zur Anzeige des Logos, des eingeloggten Benutzers und einer Logout-Schaltfläche.
2.  **Side-Panel (links):** Eine Navigationsleiste mit fester Breite für die Hauptmenüpunkte (z.B. Übersicht, Konten, Überweisungen, Einstellungen).
3.  **Zentraler Funktionsbereich (rechts):** Ein flexibler Hauptbereich, der den Inhalt dynamisch darstellt (z.B. eine Übersicht der Kontostände, eine Liste der letzten Transaktionen oder ein Formular für eine neue Überweisung).

### **Arbeitsanweisung**

1.  Öffne [https://cssgridgenerator.io/](https://cssgridgenerator.io/).
2.  Konfiguriere ein Grid, das unsere drei Hauptbereiche abbildet. Eine gute Startkonfiguration wäre:
    *   **Rows (Zeilen):** 2 (eine für den Header, eine für den Hauptinhalt)
    *   **Columns (Spalten):** 2 (eine für das Side-Panel, eine für den zentralen Funktionsbereich)
3.  Definiere die Größen der Tracks:
    *   Die erste Zeile (Header) sollte eine feste Höhe haben (z.B. `80px`).
    *   Die zweite Zeile (Hauptinhalt) sollte den Rest des verfügbaren Platzes einnehmen (`1fr`).
    *   Die erste Spalte (Side-Panel) sollte eine feste Breite haben (z.B. `240px`).
    *   Die zweite Spalte (Funktionsbereich) sollte flexibel sein (`1fr`).
4.  Platziere die `div`-Elemente aus dem Generator so, dass sie unsere Struktur widerspiegeln (z.B. muss der Header über beide Spalten reichen (`grid-column: 1 / 3`)).
5.  Stelle einen angemessenen `gap` (z.B. `20px`) für die Abstände zwischen den Bereichen ein.
6.  Exportiere den finalen HTML- und CSS-Code.
7.  Lege den Code zur Überprüfung und Integration durch das Frontend-Team bereit.
