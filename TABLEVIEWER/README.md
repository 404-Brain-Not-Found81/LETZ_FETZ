# TABLEVIEWER

Projektstand: Version 1

## Zweck
TABLEVIEWER ist ein lokaler CSV/TXT-TableViewer im übernommenen MASSEFFECT_128-Design.

## Aktuelle Hauptdatei
- `Rechner.html`

## Projektstruktur
- `assets/icons/favicon.ico` enthält das MASSEFFECT-Symbol.
- `assets/fonts/montserrat/` enthält die vorhandenen Font-Hinweisdateien/Lizenzdateien aus der Designvorlage.
- `css/tableviewer.css` enthält das vollständige TABLEVIEWER-Design.
- `js/state.js` enthält den zentralen Projektstatus.
- `js/functions/` enthält getrennte Funktionsdateien für Parsing, Rendering, Suche, Popup, Navigation und Tabellenlogik.
- `js/buttons/` enthält die Button- und Event-Bindings.
- `js/tests/` ist als Prüf-/Testordner vorbereitet.

## Umgesetzte Funktionen
- CSV/TXT-Datei lokal auswählen und laden.
- Trennzeichen automatisch erkennen.
- Tabellenkopf und Datensätze rendern.
- Spalten ein- und ausblenden.
- Datensätze pro Seite steuern.
- Erste, vorherige, nächste, letzte und zufällige Seite öffnen.
- Direkter Sprung zu einer Seite.
- Suche über die gesamte Tabelle.
- Treffer-Popup mit Sprung zum Datensatz.
- Seitenanfang und Seitenende per Button ansteuern (scrollen den Tabellenbereich).
- Werte werden unabhängig von ihrer Länge vollständig und mehrzeilig dargestellt (auch Zeilenumbrüche im Feld); die Spalten füllen die Breite, die Tabellenansicht zeigt keine Scrollbalken. Gescrollt wird per Mausrad, Tastatur oder Seitenanfang/Seitenende.

## Designstand
- Das Layout wurde auf das MASSEFFECT_128-Design übertragen.
- Projektname, Titel, Header und Footer wurden auf TABLEVIEWER angepasst.
- Favicon und Design-Assets wurden übernommen.

## Prüfstand
- Alle lokalen Pfade aus `Rechner.html` wurden geprüft.
- Alle JavaScript-Dateien wurden per Syntaxprüfung geprüft.
- Tabellen-Rendering wurde strukturell auf Header, Body, Spaltenausblendung, Pagination und lange Zellwerte ausgelegt.
- Es wurde kein WASM verwendet.
