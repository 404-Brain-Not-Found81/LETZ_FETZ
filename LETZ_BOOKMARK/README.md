# L.E.T.Z. BOOKMARK – Version 1.1.0

Lokaler Python-Bookmarkmanager mit responsiver HTML-Oberfläche in Schwarz, Orange und Metallicoptik. Keine Cloud-Verbindung, kein Konto, keine Datenbank, kein Berechnungscache und kein dauerhafter Suchindex.

## In LETZ_FETZ 1.9.0

Achte Startkachel **LETZ_BOOKMARK** öffnet die vollständige HTML-Oberfläche innerhalb des PySide6-Fensters (Qt WebEngine). Der lokale Server startet bedarfsgerecht; beim Wechsel ins Menü bleiben die Daten im RAM erhalten, beim Beenden werden WebEngine und Server geschlossen. Die integrierte Ansicht nutzt LETZ_FETZ-Farben und den nativen MENÜ-Button; der Original-Logo-Header bleibt im separaten Start erhalten. Export über Qt-Speicherdialog. Die vorhandene LETZ_FETZ-Abhängigkeit PySide6 inklusive Qt WebEngine wird benötigt. Kein persistentes Browserprofil, kein HTTP-Cache und keine Datenbank. Änderungen an Daten lösen direkte Duplikatberechnung aus, Auswahl und Accordions verändern nur die betroffene Darstellung. Standalone-Start und Dateiformat bleiben kompatibel.

**Prüfung 1.1.0:** Python-/JS-Syntax, Import/Export-Rundlauf und 40 parallele HTTP-Importe, acht HTTP-Ablehnungsfälle, Serverbeendigung und JS-Baumlogik erfolgreich geprüft. Testdaten nur für Prüfungen erzeugt, nicht ausgeliefert. Qt WebEngine nicht installiert; tatsächliche Ansicht, Drag-and-drop, Dateidialoge und Windows-Start nicht ausführbar. Chromium-Lokalnavigation durch Administratorrichtlinie blockiert. Weitere Details siehe Haupt-README von LETZ_FETZ.

## Start unter Windows

1. ZIP vollständig entpacken.
2. Python 3.10 oder neuer installieren, falls noch nicht vorhanden: https://www.python.org/downloads/ (Python Launcher oder PATH aktivieren).
3. `Start_BOOKMARK.bat` doppelklicken. Der lokale HTTP-Server wird gestartet und die Oberfläche automatisch in einem neuen Tab des Standardbrowsers geöffnet. Ist der automatische Aufruf nicht möglich, die im Konsolenfenster ausgegebene URL öffnen.
4. Das Konsolenfenster während der Nutzung geöffnet lassen. Mit Strg+C beenden.

Alternativ: `python main.py`. Für einen Start ohne Browseraufruf: `python main.py --no-browser`. Standardmäßig wird ein freier lokaler Port gewählt; optional `--port 8765`.

**Abhängigkeiten:** Python-Standardbibliothek. `requirements.txt` enthält derzeit keine Drittanbieterbibliotheken; der integrierte Start-Bootstrap installiert dort deklarierte externe Bibliotheken automatisch, falls künftig benötigt (ohne pip-Cache). Keine Node.js-Installation zur Nutzung erforderlich.

**Threads (LETZ_FETZ 1.11.0):** Die prozessverfügbaren logischen Threads werden erkannt. HTTP-/Import-Workerpool = Threads minus 1, mindestens 1. Mehrere Dateien werden bis zu diesem Budget parallel verarbeitet. GIL, Anzahl der Aufgaben und Betriebssystem begrenzen die tatsächlich erreichbare Auslastung.

## Bedienung

- Links: eine oder mehrere Browser-Bookmark-HTML-Dateien hochladen. Jede Datei besitzt einen eigenen auf-/zuklappbaren Abschnitt. Ordner und Unterordner werden hierarchisch übernommen. Quellen bleiben unverändert.
- Rechts: Zielstruktur für den Export. Desktop mit gleich breiten Spalten, Mobilgeräte untereinander.
- Lesezeichen bzw. ganze Ordner per Drag-and-drop vom linken in den rechten Bereich kopieren. Auf die Hauptebene, einen Ordnerkopf, dessen Ablagefläche oder die Zwischenräume zum Sortieren ziehen. Innerhalb der Zielstruktur wird verschoben, nicht kopiert. Ein Ordner kann nicht in sich selbst oder einen seiner Unterordner verschoben werden.
- **Alle übernehmen** kopiert sämtliche importierten Einträge mit ihren Ordnern in die rechte Hauptebene. Der Übernehmen-Button einer Datei kopiert nur diese Datei; der Übernehmen-Button eines Eintrags kopiert diesen in den ausgewählten Zielordner bzw. die Hauptebene.
- **Hauptebene wählen** hebt die Ordnerauswahl auf. Mit **Neuer Ordner** wird ein Ordner im ausgewählten Zielordner erstellt; **Unterordner** legt direkt einen Unterordner an.
- Ordner anklicken/auswählen und mit Strg+Y umbenennen. Rechtsklick oder **Menü** bietet Umbenennen, Unterordner, Verschieben und Löschen. Löschen eines Ordners entfernt auch seinen Inhalt nach Bestätigung.
- Lesezeichenkarten zeigen Name und unveränderbaren Link. **Name** ändert ausschließlich die Beschriftung. **Verschieben** öffnet die Zielordnerauswahl; **Löschen** entfernt nach Bestätigung. Diese Buttons ermöglichen die Bedienung auch ohne Drag-and-drop auf Touch-Geräten.
- Duplikate sind alle Einträge mit exakt derselben importierten URL innerhalb der Zielstruktur, unabhängig vom Ordner oder Titel. Alle betroffenen sichtbaren Karten werden rot markiert; die Gesamtzahl berücksichtigt auch zugeklappte Ordner. Nach Entfernung eines Duplikats wird die Anzeige neu berechnet. Keine URL-Normalisierung oder automatische Löschung.
- **HTML exportieren** erzeugt `LETZ_Bookmarks.html`. In Chrome, Edge oder Firefox über den jeweiligen Lesezeichenmanager aus einer HTML-Datei importieren. Die eigentliche Zuordnung zu den browserinternen Standardordnern entscheidet der Zielbrowser. Importierte Toolbar-Markierungen bleiben als Metadaten erhalten; bei mehreren solchen Ordnern kann der Zielbrowser eine eigene Zuordnung vornehmen.

## Datenverarbeitung und Grenzen

Netscape-Bookmark-HTML mit `DL`, `DT`, `H3` und `A` wird gelesen und geschrieben. Unterstützt werden leere Ordner, verschachtelte Ordner, Reihenfolge, Unicode, HTML-Entities, übliche Lesezeichenmetadaten (u. a. ADD_DATE, LAST_MODIFIED, ICON, ICON_URI, PERSONAL_TOOLBAR_FOLDER, TAGS), Beschreibungen und Trennlinien. Nicht standardisierte bzw. ausführbare HTML-Attribute werden nicht übernommen. Importiertes HTML wird nicht als UI-HTML gerendert; URLs werden nur als Text angezeigt und nie automatisch aufgerufen. Die Exportdatei enthält die Original-URLs, auch interne Browserlinks und Bookmarklets, soweit importiert.

Die Duplikatberechnung sortiert bei jeder Neuberechnung eine temporäre Liste der tatsächlichen Lesezeichenreferenzen und vergleicht benachbarte URL-Werte. Die Liste wird danach verworfen; keine Datenbank, kein Suchindex, kein Berechnungscache. Es werden nur geöffnete Ordner gerendert. Browser und Python tauschen Daten ausschließlich über die Loopback-Adresse 127.0.0.1 aus. Dateiinhalte und Bearbeitungsdaten werden nicht auf dem Server gespeichert. Beim Neuladen oder Schließen des Tabs gehen nicht exportierte Änderungen verloren. Die Anfragegröße ist auf 128 MiB je Importdatei bzw. Exportanfrage beschränkt. Extrem tiefe Verschachtelungen unterliegen den Laufzeitgrenzen von Browser und JSON. Der Browser muss JavaScript und ES-Module unterstützen (aktuelle Chrome-/Edge-/Firefox-Versionen).

Die bereitgestellte private Beispieldatei wurde nur geprüft und nicht ins Projekt aufgenommen. Das bereitgestellte Logo wurde unverändert in PNG konvertiert. Es sind keine Testdateien enthalten.

## Projektstruktur

- `main.py` – Startpunkt und Kommandozeilenargumente
- `Start_BOOKMARK.bat` – Windows-Start
- `requirements.txt` – optionale externe Abhängigkeiten
- `backend/config.py` – Pfade, Version, Workerlimit
- `backend/bootstrap.py` – automatische Abhängigkeitsinstallation
- `backend/browser.py` – Browseraufruf
- `backend/server.py` – lokaler HTTP-Server und Workerpool
- `backend/http_handler.py` – HTTP-Routen, API, Validierung und Sicherheitsheader
- `backend/bookmarks/encoding.py` – Zeichencodierung
- `backend/bookmarks/parser.py` – HTML-Import
- `backend/bookmarks/exporter.py` – HTML-Export
- `frontend/index.html` – Oberfläche
- `frontend/css/style.css` – Gestaltung und responsive Layouts
- `frontend/js/app.js` – Start und Ereignissteuerung
- `frontend/js/api.js` – Dateiimport und -export
- `frontend/js/model.js` – Baumoperationen und Duplikatberechnung
- `frontend/js/drag.js` – Drag-and-drop
- `frontend/js/editor.js` – Dialoge und Kontextmenü
- `frontend/js/render.js` – Karten, Ordner und Datei-Accordions
- `frontend/js/dom.js` – DOM-Hilfsfunktionen
- `frontend/assets/Logo.png` – Logo
- `REGELKATALOG.md` – UI-Regeln

## Technische Referenzen

- Chromium Bookmark-Format: https://chromium.googlesource.com/chromium/src/+/refs/heads/main/chrome/browser/bookmarks/bookmark_html_writer.cc
- Chromium Bookmark-Import: https://chromium.googlesource.com/chromium/src/+/HEAD/components/user_data_importer/content/content_bookmark_parser_utils.cc
- Python Workerpool: https://docs.python.org/3/library/concurrent.futures.html
- Python Browseraufruf: https://docs.python.org/3/library/webbrowser.html
- MDN Drag-and-drop: https://developer.mozilla.org/en-US/docs/Web/API/HTML_Drag_and_Drop_API
- MDN Kontextmenü: https://developer.mozilla.org/en-US/docs/Web/API/Element/contextmenu_event

## Historische Releaseprüfung 1.0.0

Erfolgreich geprüft: Python- und JavaScript-Syntax; Import/Export-Rundlauf der bereitgestellten Datei (129 Lesezeichen, 7 Ordner, vorhandene Icon-Metadaten); verschachtelte und leere Ordner, Unicode, Sonderzeichen und URL-Entities; parallele Dateiimporte, HTTP-Export und Fehlerfälle; JavaScript-Baumoperationen, Verschiebereihenfolge, Zyklenschutz, Löschungen und Duplikate (auch mit 25.000 synthetischen Einträgen). Es wurde kein Testmaterial ins Release aufgenommen.

Nicht vollständig prüfbar: Chromium blockierte in der Ausführungsumgebung die lokale Navigation durch eine Administratorrichtlinie. Daher wurden das tatsächliche Browser-Rendering, die interaktiven Drag-and-drop-/Kontextmenü-Abläufe, die native Lesezeichen-Importfunktion eines Browsers und der Windows-Batchstart nicht durch einen End-to-End-Test bestätigt. Die HTTP- und Baumlogik wurde unabhängig davon ausgeführt. Eine vollständige Engpassfreiheit und Browserkompatibilität kann ohne diese Laufzeitprüfungen nicht bestätigt werden.
