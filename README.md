# LETZ_FETZ

**Version 1.13.0** · Desktop-Werkzeugsammlung mit Python und Qt 6

[Deutsch](#letz_fetz) · [English](#english)

LETZ_FETZ bündelt eine Bildwerkstatt, Terminverwaltung, Ganzzahlrechner, Tabellenanzeige, Kurzprompts, Lesezeichenverwaltung und zwei Medienwerkzeuge in einem gemeinsamen Startmenü.

## Neuerungen in Version 1.13.0

- Sprachwahl Deutsch/Englisch über die Deutschland- bzw. Englandflagge links neben **AUFLÖSUNG**; Englisch steht links. Auswahl in `sprache.json`, getrennt von der Auflösung; wirksam nach bestätigtem Neustart. Nicht gespeicherte Inhalte gehen wie bei einem Auflösungsneustart verloren.
- Alphabetische Sortierung der Hauptmenübeschriftungen je Sprache. Neue Funktionen können künftig in `NEW_MODES` gekennzeichnet werden; das Startsymbol erhält rechts oben **NEU** bzw. **NEW**. Die vorhandenen Werkzeuge sind keine neuen Funktionen.
- Umbenannte Menüpunkte: SHORTPROMPTS, LETZ_BEDJ, BOOKMARK_MANAGER, MP4 CONVERTER/MP3 TRIMMER. Technische Modulpfade bleiben kompatibel.
- Drag-and-drop: Bilddateien in das Bilderfeld aller drei Bildmodi, CSV/TXT in TABLEVIEWER, Bookmark-HTML in BOOKMARK_MANAGER, MP4 bzw. MP3 in die jeweils aktive Medienansicht und MP3/MP4 in Bibliothek, Playlist oder Deck von LETZ_BEDJ.
- Die Bildauswahl wird wie bei der Dateiauswahl ersetzt. Bei Dateien aus mehreren Ordnern liegt der Ausgabeordner beim ersten unterstützten, sortierten Pfad. TABLEVIEWER und MP3_TRIMMER öffnen jeweils die erste passende Datei. Der Converter übernimmt mehrere MP4-Dateien.
- LETZ_BEDJ: externe Dateien werden der Bibliothek hinzugefügt; auf der Playlist werden sie an der Ablageposition einsortiert. Ein Drop auf ein Deck fügt sie am Playlist-Ende ein und startet die Playlist am betreffenden Deck. Automatisches Löschen entfernt nur den abgespielten Playlist-Eintrag, niemals die Originaldatei. Ohne diese Einstellung bleibt der Eintrag erhalten. Der FFmpeg-Ordner-Button befindet sich links neben LIBMPV. Mehrfachimporte planen die Playlist gesammelt neu.
- Sprachwahl und native Medien-Dateiübergabe beziehen sich auf das integrierte Desktopprogramm; die eigenständigen Originalstarts bleiben kompatibel und sind nicht vollständig lokalisiert. Nutzereingaben, Dateinamen und vorhandene Prompt-Inhalte werden nicht automatisch übersetzt.

## Oberfläche und HTML-Bestand

Bildwerkstatt, TERMIN-TOOL, CALCULATOR, TABLEVIEWER und LF_SHORTPROMPTS laufen im Hauptprogramm mit nativen Qt-Widgets. LETZ_BOOKMARK, LETZ MP4 CONVERTER und LETZ BEDJ verwenden beim Öffnen ihrer Werkzeugseite Qt WebEngine mit lokalen HTML-, CSS- und JavaScript-Ressourcen. Diese Dateien sind Laufzeitbestandteile. Die eigenständigen Browserstarts bleiben ebenfalls im Lieferumfang. BOOKMARK verwendet HTML zusätzlich als Austauschformat für Browser-Lesezeichen.

## LETZ_BEDJ einrichten

Die integrierte Wiedergabe öffnet die lokalen Originaldateien über zwei native libmpv-Decks. Eine zur Python-Architektur passende libmpv-Bibliothek mit Client API 2 vollständig entpacken und über **LIBMPV** im Werkzeug auswählen. Alternativ lässt sich die Bibliothek über `LETZ_LIBMPV` oder unter `LETZ_BEDJ/libmpv/` bereitstellen. Unter Windows ist `libmpv-2.dll` samt Begleitbibliotheken üblich. FFmpeg wird für Wellenformen und FFprobe bei Bedarf für die Dauerermittlung verwendet. [mpv-Installation](https://mpv.io/installation/)

## Funktionen

| Menüpunkt | Aufgabe |
|---|---|
| **BILDKOMPRIMIERUNG** | Dateigröße um **20 %, 50 % oder 80 %** reduzieren, sofern der Qualitätsschutz dies erlaubt; Format bleibt gleich. |
| **BILDKONVERTER** | Bild in **PNG, WEBP, JPEG, JPG oder ICO** umwandeln – mit maximaler Bildtreue; ICO mit sieben festen Größen. |
| **KOMPRIMIERUNG & KONVERTER** | Beides in einem Durchgang: umwandeln **und** auf 20/50/80 % Reduktion komprimieren (ICO: feste Größen haben Vorrang). |
| **TERMIN-TOOL** | Termine mit Kalender, Uhrzeit, Dauer, bis zu fünf Erinnerungen und Beschreibung verwalten; speichert kompatibel in `Termine.txt` auf dem Desktop. |
| **CALCULATOR** | Beliebig lange ganze Zahlen addieren, subtrahieren, multiplizieren und dividieren; verknüpfte Rechenschritte, Quotient und Rest, Kopieren. |
| **TABLEVIEWER** | Lokale CSV-/TXT-Dateien laden, Trennzeichen erkennen, Spalten ein-/ausblenden, paginieren, durchsuchen und zu Treffern springen. |
| **SHORTPROMPTS** | Kurzprompts in Kategorien suchen, kopieren, hinzufügen, löschen und zu eigenen Prompts kombinieren. |
| **BOOKMARK_MANAGER** | Browser-Lesezeichen als HTML importieren, Ordner und Links organisieren, exakte URL-Duplikate markieren und als HTML exportieren. |
| **MP4 CONVERTER/MP3 TRIMMER** | MP4 zu MP3 konvertieren und MP3 exakt schneiden. |
| **LETZ_BEDJ – BETA_V0.7.1** | Zwei MP3-/MP4-Decks, Medienbibliothek, Playlist, Crossfade und Video-Player. |

* Ordner ansteuern und **einzelne Bilder** oder den **ganzen Ordner** übernehmen.
* **Thumbnails** aller gewählten Bilder; Klick auf ein Bild wählt es ab bzw. wieder an, **ALLE AN / AUS** schaltet alle um.
* **LETZ_FETZ** startet die Bearbeitung.
* Ergebnisse landen im neuen Unterordner **`LETZ_FETZ_DONE`** des gewählten Ordners. Ausgangsbilder werden **nie gelöscht und nie überschrieben**.
* **Fortschrittsanzeige** mit Prozent, Anzahl, verstrichener Zeit und **Restzeit**.
* Abschlussmeldung **LETZ_FETZ_DONE** mit Button **ARCHIV**, der den Ordner `LETZ_FETZ_DONE` öffnet.
* Automatische Erkennung aller Threads, Bearbeitung mit **Threads − 1** parallelen Workern.

## Installation

Voraussetzung: **Python 3.10 oder neuer** (Windows, macOS, Linux). Das mitgelieferte TerminTool benötigt außerdem **tkinter** (standardmäßig in Windows-Python enthalten); die integrierte Bedienoberfläche verwendet PySide6 einschließlich Qt WebEngine für LETZ_BOOKMARK, LETZ MP4 CONVERTER und LETZ BEDJ. Für den MP4 CONVERTER FFmpeg, FFprobe und FFplay im Werkzeugdialog auswählen. Die Mediendienstprogramme sind separat zu installieren. Für die native BEDJ-Wiedergabe ist zusätzlich eine passende libmpv-Bibliothek (Client API 2) erforderlich; siehe Abschnitt „LETZ_BEDJ einrichten“.

```bash
pip install -r requirements.txt
```

| Bibliothek | Zweck |
|---|---|
| PySide6 | Oberfläche (Qt 6) |
| Pillow | Lesen/Schreiben aller Bildformate (libjpeg-turbo, libwebp, zlib-ng) |
| NumPy | Vektorisierte Bildmathematik |
| opencv-python-headless | SIMD-optimierte Fenstersummen für die Qualitätsmessung (SSIM) |
| Mutagen 1.47.0 | ID3-/APEv2-Metadaten und Cover beim MP3-Schnitt |

## Start

**Windows:** `LETZ_FETZ_STARTEN.bat` im Projektordner doppelklicken. Die BAT prüft Python ≥ 3.10 und startet die Anwendung ohne vorherigen zusätzlichen Bibliotheks-Importprozess. Fehlen Bibliotheken, wird beim Start ein Python-Fehler sichtbar; die BAT nennt den Installationsbefehl. Python und Abhängigkeiten werden nicht automatisch installiert.

**Terminal / plattformübergreifend:** `python -B main.py` (Windows alternativ `py -3 -B main.py`). Start aus dem Projektordner.

Das ursprüngliche TerminTool kann unabhängig über `TerminTool/start_termin_tool.bat` gestartet werden; beide Terminoberflächen verwenden dieselbe `Termine.txt` auf dem Desktop.

Die ursprünglichen HTML-Projekte (Design MASSEFFECT_128) sind vollständig in `CALCULATOR/` und `TABLEVIEWER/` enthalten und lassen sich optional weiterhin über ihre jeweilige `Rechner.html` im Browser starten. Die Python-Integration nutzt weder WebEngine noch WASM.

## Bedienung

1. **Menüpunkt wählen** – zehn Start-Buttons in drei zentrierten Reihen (4 + 3 + 3; 100 × 100 px Symbolfläche + Beschriftung). Für Termine **TERMIN-TOOL**, für Rechnungen **CALCULATOR**, für Tabellen **TABLEVIEWER**, für Kurzprompts **SHORTPROMPTS**, für Lesezeichen **BOOKMARK_MANAGER** und für Audio **MP4 CONVERTER/MP3 TRIMMER** bzw. **LETZ_BEDJ – BETA_V0.7.1** verwenden; für Bilder die jeweils bezeichneten Bildwerkzeuge.
2. **Einstellungen** – je nach Menüpunkt *KOMPRESSION* (20 %, 50 %, 80 %) und/oder *ZIELFORMAT* (PNG, WEBP, JPEG, JPG, ICO).
3. **ORDNER / BILDER WÄHLEN** – im Auswahlfenster zum Ordner navigieren (Ordnerbaum, Pfadfeld, HOCH, START, BILDER, DESKTOP).
   * **AUSWAHL ÜBERNEHMEN**: markierte Bilder (Strg/Umschalt für Mehrfachauswahl, Doppelklick übernimmt ein Bild).
   * **GANZEN ORDNER ÜBERNEHMEN**: alle unterstützten Bilder des Ordners.
4. **Thumbnails prüfen** – Klick auf eine Kachel wählt das Bild ab (abgedunkelt, „ABGEWÄHLT“) oder wieder an.
5. **LETZ_FETZ** – Bearbeitung startet; Fortschritt und Restzeit laufen unten mit. Eingaben sind währenddessen gesperrt.
6. **LETZ_FETZ_DONE** – Zusammenfassung; **ARCHIV** öffnet den Ergebnisordner (auch später über den ARCHIV-Button der Werkstatt).

## SHORTPROMPTS

* **MENÜ** und **SCHLIESSEN** führen zurück zur Startansicht. Die Seite wird erst beim ersten Aufruf erzeugt. Der Promptgenerator-Entwurf bleibt während der laufenden LETZ_FETZ-Sitzung beim Menüwechsel erhalten, wird jedoch nicht gespeichert.
* **SUCHE** berücksichtigt beliebig kombinierte Wörter in Kategorienamen, Kurzprompt und Beschreibung, ohne Groß-/Kleinschreibung. Kleine Suchergebnismengen öffnen sich automatisch, größere bleiben kompakt. **LEEREN**, **ALLE ÖFFNEN** und **ALLE SCHLIESSEN** aktualisieren die Ansicht und den Buttonzustand.
* Eine Kategorie über den Pfeil öffnen. Kurzprompt auswählen: rechts erscheinen der vollständige Befehl und die Beschreibung. **KOPIEREN** kopiert nur den Befehl, **LÖSCHEN** entfernt ihn nach Bestätigung. **KATEGORIE LÖSCHEN** entfernt die gesamte Kategorie einschließlich aller Einträge, auch bei aktiver Suche.
* **PROMPT HINZUFÜGEN** öffnet die Auswahl bestehender oder einer neuen Kategorie. Einzeiliger Kurzprompt mit `/` (max. 300 Zeichen), Kategoriename (max. 200 Zeichen), Beschreibung (max. 10.000 Zeichen); Duplikate werden ohne Änderung der Datei abgewiesen. Speichern erfolgt sofort und atomar. Die ursprünglichen Einträge bleiben unabhängig von den Regeln für neue Prompts unverändert erhalten.
* **PROMPTGENERATOR** erlaubt freie Texteingabe und Kombination kopierter Kurzprompts; **VOLLSTÄNDIGEN PROMPT KOPIEREN** übernimmt den gesamten Editorinhalt einschließlich Zeilenumbrüchen. Kein automatischer Versand an eine KI.
* JSON-Datei muss beschreibbar sein. Bei Lesefehlern wird die Verzeichnisverwaltung gesperrt; bei Schreibfehlern bleibt die bisherige Datei erhalten. Original-HTML-Anwendung separat über `LF_SHORTPROMPTS/START_LF_SHORTPROMPTS.bat` oder `python -B LF_SHORTPROMPTS/server.py --open-browser` startbar. Kein gleichzeitiges Bearbeiten in beiden Prozessen.

## BOOKMARK_MANAGER

* **DATEIEN HOCHLADEN** importiert eine oder mehrere Browser-Bookmark-HTML-Dateien mit Ordnern, Unterordnern, Beschreibung und unterstützten Metadaten. Links bleiben unveränderbar und werden nicht automatisch geöffnet.
* Auf-/zuklappbare Datei- und Ordnerabschnitte; **ALLE ÜBERNEHMEN** kopiert alle Quellen auf die Hauptebene. Einzelne Dateien, Ordner oder Lesezeichen lassen sich über **ÜBERNEHMEN** in den ausgewählten Zielordner kopieren. Drag-and-drop kopiert von links nach rechts und verschiebt innerhalb der Zielstruktur; Einfügepositionen und Zyklenschutz bleiben erhalten.
* **NEUER ORDNER**, **UNTERORDNER**, **HAUPTEBENE WÄHLEN**, **NAME**, **VERSCHIEBEN**, **LÖSCHEN** und Kontextmenü; Strg+Y benennt den ausgewählten Ordner um. Löschungen werden bestätigt. Identische URLs werden rot markiert und auch in zugeklappten Ordnern gezählt; keine automatische Löschung.
* **HTML EXPORTIEREN** öffnet den Qt-Speicherdialog für die browserkompatible Datei `LETZ_Bookmarks.html`. In Chrome, Edge oder Firefox über den jeweiligen Lesezeichenmanager importieren. Der Zielbrowser entscheidet über Standardordner und Bookmarklets.
* **MENÜ** und **SCHLIESSEN** führen zurück zur Startansicht. Die Daten bleiben bis zum Beenden/Neustart der laufenden Anwendung im Arbeitsspeicher; unexportierte Änderungen gehen beim Beenden verloren. Keine automatische Speicherung. Originalprogramm separat via `LETZ_BOOKMARK/Start_BOOKMARK.bat` oder `python LETZ_BOOKMARK/main.py` startbar.
* Backend bindet ausschließlich an `127.0.0.1`; Host-/Origin-Prüfung, CSP, keine HTTP-Caches, kein dauerhafter Suchindex und keine Datenbank. Originaldateien werden nicht geändert. Grenze: 128 MiB je Importdatei/Exportanfrage; extrem tiefe Verschachtelung unterliegt den Browser- und JSON-Laufzeitgrenzen.

## MP4 CONVERTER/MP3 TRIMMER

* **MP4_TO_MP3:** FFmpeg-bin-Ordner mit FFmpeg, FFprobe und FFplay wählen; eine MP4, mehrere MP4 oder einen Ordner einschließlich Unterordnern auswählen. Parallelität automatisch: verfügbare logische Threads minus 1, mindestens 1. Ausgabe als MP3 (libmp3lame VBR Q0) mit Titel, Metadaten und Cover bzw. Platzhalter im gemeinsamen Ordner `LETZ_MP3_KONVERTIERT`. Eingangs-/Ausgabelisten können geleert werden, ohne Dateien zu löschen.
* **MP3_TRIMMER:** MP3 wählen, Wellenform und Schnittmarkierungen verwenden, Start/Ende in Sekunden eingeben oder direkt ziehen, vollständigen Titel bzw. markierten Bereich abspielen, Stopp, Schnitt exportieren. Ausgabe im Ordner `TRIMMED`; Sample-genaue Bereichsberechnung, mindestens 50 ms (bei kürzeren Quellen gesamte Datei), vorhandene Tags soweit vom Originalverfahren unterstützt. Quelldateien bleiben unverändert.
* Bei fehlender MP3-Codec-Unterstützung des eingebetteten Browsers wird die vollständige Vorschau als WAV gestreamt. Dieser Fallback ist nicht beliebig seekbar und unterliegt der WAV-Größengrenze (4 GiB). Die normale MP3-Wiedergabe bleibt unverändert. Beim Verlassen des Tools wird die Wiedergabe beendet; Konvertierungen und Exporte laufen weiter.
* Die ursprüngliche Anwendung ist separat über `LETZ_MP4_CONVERTER/START_LETZ.bat` bzw. `python -B main.py` aus diesem Unterordner startbar. Die dortige README enthält die Details des Originalverfahrens.

## Terminverwaltung

Dieses Tool ist ein Prompt für ChatGPT/Gemini um einen Termin in den Kalender einzutragen. Es legt selbst keine Termine in externen Kalendern an.

* **Integrierte PySide6-Oberfläche** im gleichen Schwarz-/Orange-/Metall-Design: **MENÜ** zurück zur Startseite, ohne die Bildfunktionen zu verändern.
* **Termin anlegen:** optionales Emoji (Standard 📆), Termintitel, Datum (`TT.MM.JJJJ`), Uhrzeit (`HH:MM`), Termindauer von 1 bis 10080 Minuten (Standard 5; frei eingeben oder aus Vorgaben wählen), Beschreibung und bis zu fünf Erinnerungen.
* **Eingabehilfen:** vollständiger Monatskalender mit Monat vor/zurück, Tagesauswahl und **HEUTE**; Uhrzeitpicker für Stunden und Minuten; je Erinnerungsfeld Auswahl von 1 bis 999 Minuten, Stunden, Tagen oder Wochen, mit **LEEREN**. Freitexteingaben und Erinnerungsvorgaben bleiben verfügbar.
* **Termine:** **HINZUFÜGEN**, Zeile in der Übersicht auswählen und **AKTUALISIEREN**, **AUSWAHL LÖSCHEN**, **ALLE LÖSCHEN** sowie **LEEREN**. Änderungen einzelner Termine aktualisieren nur die betroffene Tabellenzeile.
* **Speichern:** **SPEICHERN** schreibt die gesamte Liste atomar als UTF-8 mit BOM in `Termine.txt` auf dem Desktop. Maximal 100 Termine. Ohne Erinnerung wird automatisch „30 Minuten vorher“ ausgegeben. Die Datei wird beim nächsten Start wieder geladen, ältere Dateien ohne Termin-Dauer bleiben lesbar.
* **Wichtig:** Bearbeitungen bleiben bis zum Klick auf **SPEICHERN** nur in der Oberfläche. Die im Ausgangsarchiv vorhandene `TerminTool/Termine.txt` bleibt als unveränderte Lesequelle erhalten, wenn noch keine Desktop-Datei existiert. Eine vorhandene Desktop-Datei hat Vorrang; gespeichert wird ausschließlich auf dem Desktop. Unter Windows wird der tatsächliche Desktop über SHGetKnownFolderPath ermittelt, auch bei Umleitung (z. B. OneDrive). Auf anderen Systemen wird `~/Desktop` verwendet. Kein Cache, keine Indexdatei und keine Datenbank.

## CALCULATOR

* **Eingaben A und B:** positive/negative Ganzzahlen als Dezimaltext, Leerzeichen und Zeilenumbrüche werden ignoriert. Auch mehr als 4300 Ziffern werden korrekt verarbeitet.
* **Operator:** Addition, Subtraktion, Multiplikation oder Ganzzahldivision. Division zeigt Quotient (in Richtung Null gerundet), Rest und Kontrollrechnung; Division durch 0 und fehlerhafte Eingaben werden gemeldet.
* **Schrittkette:** **SCHRITT HINZUFÜGEN** verbindet automatisch den exakten Zahlenwert des vorherigen Schritts mit dem nächsten, bei Division den Quotienten. Eingabeänderungen lösen eine Neuberechnung aus.
* **Buttons:** **ALLES NEU BERECHNEN**, **ALLES LEEREN**, je Schritt **ENTFERNEN** und **ERGEBNIS KOPIEREN**. **MENÜ** führt zur Startseite. Keine Zwischenergebnis-Speicherung.

## TABLEVIEWER

* **DATEI WÄHLEN:** CSV-/TXT-Dateien lokal öffnen. UTF-8 (mit/ohne BOM) sowie übliche Windows-ANSI-Dateien werden verarbeitet. Komma, Semikolon, Pipe, Tabulator oder Leerzeichen werden automatisch erkannt; CSV-Anführungszeichen und mehrzeilige Felder werden unterstützt.
* **SPALTEN EIN-/AUSBLENDEN:** aufklappbare Spaltenauswahl mit Kontrollkästchen im LETZ_FETZ-Stil.
* **Navigation:** 25/50/100/250/500 Datensätze pro Seite; **ERSTE SEITE**, **VORHERIGE**, **NÄCHSTE**, **LETZTE SEITE**, **ZUFÄLLIGE SEITE**, **GEHE**, **SEITENANFANG**, **SEITENENDE**.
* **Tabellenansicht (v1.3.0):** Jeder Wert wird unabhängig von seiner Länge vollständig dargestellt. Lange Werte werden mehrzeilig umbrochen (an Wortgrenzen, überlange Wörter notfalls innerhalb des Wortes), Zeilenumbrüche im Feld bleiben erhalten. Die Spalten teilen sich die verfügbare Breite, die Zeilenhöhe passt sich dem Inhalt an. Die Tabellenansicht zeigt keine Scrollbalken; gescrollt wird per Mausrad, Tastatur oder **SEITENANFANG** / **SEITENENDE**.
* **SUCHEN:** vollständiger Durchlauf aller geladenen Datensätze ohne Suchindex. Der Trefferdialog zeigt die Spaltenwerte und bietet **ZUM DATENSATZ**; bei keinem Treffer erscheint eine Meldung. **MENÜ** führt zurück.
* Die ausgewählte Datei wird nur gelesen, niemals verändert. Keine Datenbank, kein Cache und keine persistenten Indexdateien.

Fenster: **AUFLÖSUNG** (nur Hauptfenster, vor MIN) wählt die Auflösung der Ansicht, **MIN** minimiert, **VOLLBILD** schaltet Vollbild ein/aus (auch F11, Doppelklick auf die Titelleiste; Esc verlässt Vollbild), **SCHLIESSEN** schließt. Fenster lassen sich an den Kanten in der Größe ziehen und über die Titelleiste verschieben.

**SCHLIESSEN im Hauptfenster (v1.3.0):** Ist ein Tool geöffnet (Bildmodi, TERMIN-TOOL, CALCULATOR, TABLEVIEWER), führt SCHLIESSEN zurück zur Hauptansicht mit den Tools – wie MENÜ. Erst SCHLIESSEN auf der Hauptansicht beendet das Programm vollständig. Während einer laufenden Bildbearbeitung ist die Rückkehr gesperrt (Hinweis erscheint). Wird das Fenster über das Betriebssystem geschlossen (z. B. Alt+F4, Taskleiste), beendet sich das Programm wie bisher; läuft eine Bearbeitung, fragt es vorher nach. In Dialogen schließt SCHLIESSEN wie bisher nur den Dialog.

## AUFLÖSUNG (v1.3.0)

* **Auswahl:** STANDARD (SYSTEM) oder 1024 × 768, 1280 × 720, 1280 × 800, 1366 × 768, 1440 × 900, 1600 × 900, 1680 × 1050, 1920 × 1080, 1920 × 1200, 2560 × 1440, 2560 × 1600, 3840 × 2160. **ÜBERNEHMEN** speichert, **ABBRECHEN** verwirft.
* **Wirkung:** Die gesamte Darstellung wird skaliert – Hauptfenster, Schrift, Buttons, Tabellen und alle Dialoge im gleichen Verhältnis. Das Hauptfenster erhält genau die gewählte Pixelgröße (bei kleinerem Bildschirm auf den freien Bereich begrenzt). STANDARD verwendet wie bisher die Skalierung des Betriebssystems.
* **Mathematik:** Basislayout B = 1240 × 820. Für W × H gilt der Faktor `s = min(W / 1240, H / 820)`; das Fenster bekommt die logische Größe `(W / s) × (H / s)` = W × H physische Pixel, das Basislayout passt immer vollständig hinein. Die Betriebssystem-Skalierung wird bei gewählter Auflösung abgeschaltet, damit allein `s` gilt.
* **Speichern:** atomar in `einstellungen.json` im Projektordner (`{"aufloesung": "1920x1080"}`); beim nächsten Start wird die Auflösung projektweit für jedes Fenster wieder verwendet. Fehlt die Datei oder ist sie ungültig, gilt STANDARD. Ist der Projektordner schreibgeschützt, erscheint ein Hinweis.
* **Neustart:** Qt übernimmt die Skalierung nur beim Programmstart. Nach dem Speichern bietet LETZ_FETZ **JETZT NEU STARTEN** oder **SPÄTER** an (nicht gespeicherte Termine gehen beim Neustart verloren). Während einer Bildbearbeitung wird nur gespeichert und beim nächsten Start angewendet.

## Unterstützte Formate

| Menüpunkt | Eingang | Ausgang |
|---|---|---|
| Bildkomprimierung | PNG, JPG/JPEG (auch .jpe/.jfif), WEBP | gleiches Format, gleiche Endung |
| Bildkonverter / Kombi | zusätzlich BMP, TIF/TIFF, GIF | PNG, WEBP, JPEG, JPG, ICO |

## So arbeitet die Komprimierung (Mathematik)

**Ziel:** Für die gewählte Stufe *p* ∈ {20, 50, 80} % gilt die Zielgröße
`T = Originalgröße × (1 − p)` – also *mindestens* *p* % kleiner.

**Qualitätsschutz:** Jede Kandidatendatei wird dekodiert und mit dem Ausgangsbild verglichen.
Maß ist die **gewichtete SSIM** (Structural Similarity, gleitendes 8×8-Fenster, Kanäle Y : Cb : Cr = 6 : 1 : 1).
Ein Ergebnis wird nur akzeptiert, wenn **SSIM ≥ 0,98** – ab diesem Wert gilt ein Bild als visuell nicht vom Ausgangsbild zu unterscheiden. Die Auflösung bleibt bei den bisherigen Bildformaten unverändert; ICO bildet die unten beschriebene Ausnahme.

**Suche der besten Kodierung:** Pro Bild wird eine „Leiter“ von Kodierungen mit absteigender Qualität gebildet
(z. B. JPEG Originaltabellen, Q95 … Q30; WEBP verlustfrei, Q100 … Q30; PNG verlustfrei, 256/128/64 Farben mit Fehlerdiffusion). Dann gilt:

1. `i* = kleinste Stufe mit Dateigröße ≤ T` (höchste Qualität, die das Ziel erreicht)
2. Ist `SSIM(i*) ≥ 0,98` → Ergebnis. Sonst hat **die Qualität Vorrang**: höchste Kompression, die den Schutz noch erfüllt.
3. Wird im selben Format nichts kleiner als das Original, wird das Original 1:1 übernommen.

Beide Grenzen werden mit abgesicherter **Interpolationssuche (Regula falsi / Illinois-Verfahren)** gefunden: im Mittel ~6 Kodierungen und ~2–3 Qualitätsmessungen pro Bild statt bis zu 70. Das Verfahren wird gegen eine vollständige Durchsuchung der Stufen getestet; laufende Stützstellen bleiben nur für die aktuelle Berechnung erhalten.

**Wichtig:** Ist ein Bild bereits stark komprimiert, kann eine hohe Stufe (z. B. 80 %) nicht ohne sichtbaren Verlust erreicht werden. Dann wird so weit komprimiert, wie der Qualitätsschutz erlaubt; die Abschlussmeldung zeigt, wie viele Bilder das Ziel erreicht haben und bei wie vielen der Qualitätsschutz gegriffen hat. Bei Formaten ohne feine Zwischenstufen (PNG) kann die Reduktion auch größer als gewählt ausfallen.

## Windows-Icons (ICO)

* In beiden Konvertierungsmodi als **ICO** auswählbar. Ausgangsdatei: PNG mit tatsächlicher Transparenz, mindestens 1024 × 1024 Pixel (beide Seiten). Ungeeignete Dateien werden einzeln mit Fehlermeldung abgewiesen.
* Eine ICO-Datei enthält exakt 16 × 16, 24 × 24, 32 × 32, 48 × 48, 64 × 64, 128 × 128 und 256 × 256 Pixel. RGBA-Alphakanal bleibt in allen Größen erhalten; nicht quadratische Vorlagen werden proportional auf transparentem Grund eingepasst.
* Die große Vorlage wird einmal auf das 256-Pixel-Icon skaliert; kleinere Varianten werden daraus mit Lanczos berechnet. Die eingebetteten PNG-Bilder werden verlustfrei kodiert. Bei verfehltem Kombi-Ziel wird zusätzlich die optimierte PNG-Kodierung versucht und nur bei kleinerem Ergebnis übernommen. Das Verkleinern selbst ist nicht pixelverlustfrei.
* Im Kombi-Modus werden die 20/50/80-%-Zielgröße und deren tatsächliche Erreichung weiterhin berechnet. Alle sieben Größen und die Transparenz haben Vorrang. Eine garantierte Prozentreduktion und Vollbild-SSIM sind bei ICO nicht möglich; das Ergebnis kann größer als das Original sein.

## So arbeitet die Konvertierung

* **Verlustfreie Quelle → PNG/WEBP:** verlustfrei (pixelgenau, inkl. Transparenz).
* **→ JPEG/JPG:** Qualität 95 mit voller Farbauflösung (4:4:4); Transparenz wird auf Weiß gesetzt (JPEG kennt keine Transparenz).
* **Verlustbehaftete Quelle → WEBP:** Qualität 95.
* **Gleiches Format** (z. B. `.jpg` → `.jpeg`): Datei wird **1:1 byte-genau** übernommen – kein Generationsverlust.
* Bei den bisherigen Zielformaten werden ICC-Farbprofil, EXIF und DPI übernommen. Beim Formatwechsel wird die EXIF-Ausrichtung in die Pixel übernommen (jeder Betrachter zeigt das Bild richtig herum).
* 16-Bit-Graustufen werden korrekt auf 8 Bit skaliert; CMYK wird über das eingebettete ICC-Profil farbrichtig nach sRGB umgerechnet.

## Ausgabeordner `LETZ_FETZ_DONE`

* Wird im gewählten Ordner angelegt (bzw. weiterverwendet, falls vorhanden).
* Dateiname = Originalname, beim Konvertieren mit neuer Endung.
* Gleichnamige Quellen (z. B. `bild.png` und `bild.jpg` → WEBP) werden eindeutig benannt: `bild_png.webp`, `bild_jpg.webp`.
* Vorhandene Dateien werden **nie überschrieben** (Zähler `_2`, `_3`, …).
* Geschrieben wird über eine Temporärdatei mit anschließendem Umbenennen – es entstehen nie halbe Dateien.

## Rechenwege und Parallelisierung

- CALCULATOR verarbeitet Ganzzahlen mit beliebiger Ziffernzahl innerhalb der verfügbaren Systemressourcen. `divmod` liefert Quotient und Rest gemeinsam. Der CHECK zeigt die daraus folgende Identität mit dem Originaldividenden an. Bei langen Operanden entfällt damit eine weitere Großzahlmultiplikation.
- TABLEVIEWER liest Datensätze sequenziell. Der Import überspringt das Zusammensetzen von Zeilen, die schon am Präfix eindeutig von wiederholten Überschriften abweichen. Die Ansicht zeigt die aktuelle Seite über ein Qt-Tabellenmodell. Die Suche liest die aktuellen Zeilen direkt.
- Die Bildvorschau dekodiert parallel und sendet jedes fertige Vorschaubild sofort. Fortschrittsmeldungen sind auf höchstens 20 pro Sekunde plus Abschlussmeldung begrenzt. Die Vorschau-Warteschlange enthält höchstens doppelt so viele ausstehende Aufträge wie Worker.
- Bildstapel verwenden separate Prozesse. Das Budget für parallelisierbare Aufträge richtet sich nach den verfügbaren logischen Threads abzüglich eines Threads und beträgt mindestens einen Worker. Codec, Dateizugriff und Hardware bestimmen die tatsächliche Auslastung.
- Berechnungen verwenden weder einen Ergebnis-Cache noch einen Suchindex oder eine Datenbank. Aktuelle Eingaben, Zwischenwerte einer laufenden Rechnung, angezeigte Vorschaubilder und Medienpuffer sind Teil der laufenden Verarbeitung.

## Projektstruktur

| Pfad | Inhalt |
|---|---|
| `main.py`, `LETZ_FETZ_STARTEN.bat` | Python-Einstieg und Windows-Starter |
| `letz_fetz/` | Qt-Oberfläche, Bildverarbeitung, Rechner, Tabellenimport und Stapelverarbeitung |
| `TerminTool/`, `LF_SHORTPROMPTS/` | Terminverwaltung und Kurzprompt-Daten mit eigenständigen Startmöglichkeiten |
| `CALCULATOR/`, `TABLEVIEWER/` | Eigenständige Browserfassungen |
| `LETZ_BOOKMARK/`, `LETZ_MP4_CONVERTER/`, `LETZ_BEDJ/` | Werkzeugmodule mit Python-Logik und eingebetteter Weboberfläche |
| `REGELKATALOG.md`, `PRUEFBERICHT_INTEGRATION.md` | Projektregeln und historischer Integrationsbericht |

## Grenzen

- Die Bildwerkstatt übernimmt Bilder direkt aus dem ausgewählten Ordner. Beim Konvertieren animierter GIF-/WEBP-Dateien wird nur das erste Bild verwendet. HEIC und AVIF sind in der Dateiauswahl nicht vorgesehen.
- Die Auflösungseinstellung wird nach Neustart wirksam.
- Das Quellarchiv enthält die Projektdateien und Assets. Python, Python-Pakete und externe Programme werden entsprechend den Installationshinweisen bereitgestellt.

## Historischer Prüfstand – Version 1.12.2

| Vergleich unter Windows mit Python 3.12 | Vorher | Version 1.12.2 |
|---|---:|---:|
| CSV-Import, 250.000 Datensätze | 1.841 ms | 1.501 ms |
| Division, 100.000-stelliger Dividend und 50.001-stelliger Divisor | 147,5 ms | 133,0 ms |
| Fortschrittsmeldungen bei 1.000 simulierten Vorschaubildern | 1.000 | 7 |

CSV und Division wurden mit identischen Eingaben und Ausgaben verglichen. Die Laufzeiten sind Mediane lokaler Stichproben. Geprüft wurden außerdem die sieben nativen Menüwege, zentrale Rechnerbedienelemente, die Tabellenübergabe und die HTML-Antworten der drei lokalen HTTP-Dienste. Die vollständige WebEngine- und Medienprüfung ist offen. Der Windows-Prüfprozess bricht bereits beim Anlegen eines isolierten Qt-WebEngine-Profils ohne LETZ_FETZ-Code ab.

## Prüfstand – Version 1.13.0

- Alle 67 Python-Dateien und 49 JavaScript-Dateien wurden syntaktisch geprüft. Keine Syntaxfehler festgestellt.
- Die vollständige interaktive Qt-/WebEngine-/libmpv-Prüfung, visuelle Prüfung der Sprachvarianten und plattformspezifische Drag-and-drop-Prüfung stehen aus: PySide6 und libmpv sind in der Prüfumgebung nicht verfügbar. Vollständigkeit sämtlicher dynamischer Übersetzungen und Beseitigung aller Laufzeitengpässe sind daher nicht bestätigt.
- Keine neuen gespeicherten Testdateien; bestehende historische Prüfberichte bleiben erhalten.

## Technische Quellen

- [Qt WebEngine für Python](https://doc.qt.io/qtforpython-6/overviews/qtwebengine-overview.html)
- [Qt Model/View](https://doc.qt.io/qt-6/model-view-programming.html)
- [Python-Ganzzahlen und Dezimalkonvertierung](https://docs.python.org/3/library/stdtypes.html#integer-string-conversion-length-limitation)
- [Python ZIP-Archive](https://docs.python.org/3/library/zipfile.html)

- [Qt Drag and Drop](https://doc.qt.io/qt-6/dnd.html)
- [Qt Internationalization](https://doc.qt.io/qt-6/internationalization.html)
- [MDN File drag and drop](https://developer.mozilla.org/en-US/docs/Web/API/HTML_Drag_and_Drop_API/File_drag_and_drop)

---

# English

**Version 1.13.0** · Python and Qt 6 desktop toolkit

[Deutsch](#letz_fetz) · [English](#english)

LETZ_FETZ combines image processing, appointment prompts, arbitrary-precision integer arithmetic, tabular data viewing, short prompts, bookmark management and two media tools in a single desktop application.

## What's new in 1.13.0

- Select English or German using the England and Germany flags, respectively, immediately to the left of **RESOLUTION**. English is on the left. The preference is stored separately in `sprache.json` and applied after a confirmed restart. Unsaved content is lost on restart.
- The main menu is sorted alphabetically in the selected language. Future new tools can be marked in `NEW_MODES`, which displays **NEW** or **NEU** at the top right of their tile. Existing tools are not marked as new.
- New menu labels: SHORTPROMPTS, LETZ_BEDJ, BOOKMARK_MANAGER and MP4 CONVERTER/MP3 TRIMMER. Existing module paths remain unchanged.
- Drop images into any of the three image workspaces, CSV/TXT files into TABLEVIEWER, bookmark HTML into BOOKMARK_MANAGER, and MP4 or MP3 files into the corresponding media view. In LETZ_BEDJ, drop MP3/MP4 files into the library, playlist or decks.
- Image drops replace the current selection; for mixed directories the output folder is based on the first supported sorted path. TABLEVIEWER and MP3_TRIMMER accept the first matching file; the converter accepts multiple MP4 files.
- LETZ_BEDJ imports external media into the library and inserts playlist drops at the chosen position. A deck drop appends entries and starts the playlist on that deck. Automatic removal removes played playlist entries, not original files. When disabled, the entries remain in place. The FFmpeg folder button is immediately left of LIBMPV. Batch insertion consolidates playlist replanning.
- Language selection and native media drop support apply to the integrated desktop application. Standalone original launchers remain available but are not fully localized. User data, file names and existing prompt content are not automatically translated.

## Tools

| Menu item | Purpose |
|---|---|
| **BOOKMARK_MANAGER** | Import, organize and export browser bookmark HTML; flag identical URLs. |
| **CALCULATOR** | Arbitrary-precision integer arithmetic, linked steps, quotient and remainder. |
| **IMAGE COMPRESSION** | Reduce file size by 20%, 50% or 80%, subject to quality protection. |
| **IMAGE CONVERTER** | Convert to PNG, WEBP, JPEG, JPG or ICO with high fidelity. |
| **COMPRESSION & CONVERTER** | Convert and compress in a single pass; ICO sizes take priority. |
| **LETZ_BEDJ** | Two MP3/MP4 decks, library, playlist, crossfade and video player. |
| **MP4 CONVERTER/MP3 TRIMMER** | Convert MP4 to MP3 and trim MP3 precisely. |
| **SHORTPROMPTS** | Search, copy, create, delete and combine categorized short prompts. |
| **TABLEVIEWER** | Open CSV/TXT, detect delimiters, manage columns, paginate and search. |
| **APPOINTMENT TOOL** | Prepare appointment details and calendar prompts with reminders. |

## Installation and launch

Requires Python 3.10+ on Windows, macOS or Linux. Install dependencies with `pip install -r requirements.txt`.

| Dependency | Purpose |
|---|---|
| PySide6 | Native Qt 6 widgets and Qt WebEngine for the embedded media and bookmark tools |
| Pillow | Image decoding and encoding |
| NumPy | Vectorized image mathematics |
| opencv-python-headless | SSIM window calculations |
| Mutagen 1.47.0 | MP3 metadata and artwork |

On Windows, double-click `LETZ_FETZ_STARTEN.bat`; on other systems run `python -B main.py` from the project directory. The launcher checks the Python version but does not install dependencies. The standalone appointment tool uses tkinter. The original HTML calculator and table viewer remain available in their respective directories. Standalone short prompts, bookmarks and media tools retain their original launchers.

### Media dependencies

Install FFmpeg, FFprobe and FFplay separately and select their binary directory in the converter. LETZ_BEDJ requires a libmpv library matching Python's architecture, with client API 2 (typically `libmpv-2.dll` on Windows). Select it using **LIBMPV**, set `LETZ_LIBMPV`, or place the library and dependencies in `LETZ_BEDJ/libmpv/`. FFmpeg provides waveforms and FFprobe can determine duration. See [mpv installation](https://mpv.io/installation/).

## Image workflow

1. Select the appropriate image tool and choose compression level (20%, 50%, 80%) and/or output format.
2. Select images or a folder using the picker, or drop supported files into the image area.
3. Click thumbnails to include/exclude images; use the all-on/all-off controls for bulk selection.
4. Start processing with **LETZ_FETZ**. Progress, elapsed time and estimated remaining time are displayed.
5. Open **ARCHIVE** to access `LETZ_FETZ_DONE`. Source images are never overwritten or deleted. Existing output names are disambiguated and files are written atomically.

| Mode | Input | Output |
|---|---|---|
| Compression | PNG, JPEG/JPG/JPE/JFIF, WEBP | Same format |
| Conversion / combined | Above plus BMP, TIFF/TIF, GIF | PNG, WEBP, JPEG, JPG, ICO |

Compression searches candidate encodings for the requested size reduction while prioritizing weighted SSIM of at least 0.98 (8×8 sliding window; Y:Cb:Cr weights 6:1:1). If no smaller candidate is acceptable, same-format compression preserves the original. The safeguarded interpolation search reduces encoding and quality evaluations. Already compressed images may not reach the target. Conversion preserves pixels for lossless PNG/WEBP, uses JPEG quality 95 with 4:4:4 chroma, and preserves same-format inputs byte-for-byte. JPEG transparency is composited on white; ICC, EXIF orientation and DPI are handled by the existing conversion pipeline. ICO requires a genuinely transparent PNG of at least 1024×1024 and produces 16, 24, 32, 48, 64, 128 and 256 pixel variants. Icon sizes and transparency take priority over compression targets. Animated inputs use only the first frame; HEIC/AVIF are not supported by the picker.

## Appointment tool

**This tool is a prompt for ChatGPT/Gemini to add an appointment to the calendar.** It does not directly create external calendar events.

Enter title, optional emoji, date, time, duration (1–10,080 minutes), description and up to five reminders. Calendar, time and reminder pickers are available. Add, update or delete entries and save up to 100 appointments. Save writes `Termine.txt` on the desktop atomically as UTF-8 with BOM; a 30-minute reminder is used when none is specified. Existing older files remain readable. The bundled original file is used only when no desktop file exists. Unsaved edits are lost on exit. Both appointment interfaces share the desktop file.

## CALCULATOR and TABLEVIEWER

CALCULATOR accepts signed integers of arbitrary length within system resources. Addition, subtraction, multiplication and integer division are available; division truncates toward zero, returns the remainder and displays a check. Linked steps use the exact previous result (quotient for division). Recalculate, clear, remove and copy controls are provided. No result cache, index or database is used.

TABLEVIEWER reads local CSV/TXT files without changing them. UTF-8 with or without BOM and common Windows encodings are supported. Delimiters include comma, semicolon, pipe, tab and space; quoted and multiline fields are handled. Select visible columns and page sizes of 25/50/100/250/500 records. Navigation includes first, previous, next, last, random and direct page access. Values wrap to fit; field line breaks are preserved. Search scans the loaded records directly, and the result dialog navigates to the selected record. No database or persistent search index is used.

## SHORTPROMPTS

Search category names, prompt commands and descriptions without case sensitivity. Expand/collapse categories, copy commands, delete entries or entire categories after confirmation. Create a category or prompt with validation (command starts with `/`, max. 300 characters; category 200; description 10,000). Duplicate entries are rejected; changes are saved atomically to the existing JSON directory. The prompt generator combines free text and copied commands; it copies the full editor and does not send anything to an AI. Drafts remain in memory during the session. Do not edit the same prompt directory concurrently in the standalone and integrated application.

## BOOKMARK_MANAGER

Import one or more browser bookmark HTML files, including folders, nested folders, descriptions and supported metadata. Drag and drop to copy from source to destination or rearrange the destination tree. Rename, move, create or delete folders and bookmarks; duplicates are flagged by exact URL, never removed automatically. Export browser-compatible `LETZ_Bookmarks.html`. Unexported edits remain in memory only. The loopback server binds to `127.0.0.1`, validates Host/Origin and applies CSP and no-store headers. Maximum request size is 128 MiB. Deep nesting is limited by runtime constraints.

## MP4 CONVERTER/MP3 TRIMMER

- **MP4_TO_MP3:** select multiple MP4 files, a directory including subdirectories, or drop MP4 files. Encoding uses libmp3lame VBR Q0; metadata and artwork are retained where supported. Output is written to `LETZ_MP3_KONVERTIERT`. Parallelism uses logical CPU threads minus one, minimum one.
- **MP3_TRIMMER:** open or drop an MP3, set sample-accurate start/end markers, preview and export to `TRIMMED`. Minimum cut is 50 ms unless the source is shorter. Original files are preserved. A WAV preview fallback is available if embedded MP3 decoding is unavailable; its seeking and 4 GiB WAV limit apply. Leaving the tool stops playback while conversions/exports continue.

## LETZ_BEDJ

Load local MP3/MP4 media and assign it to either native libmpv deck or the playlist. The library, playlist and deck accept external file drops in the integrated application. Use playlist scheduling, crossfade and video playback with the existing automatic removal option. The source files are never deleted. The FFmpeg and LIBMPV controls configure the external dependencies. The standalone browser version remains available as an original launcher.

## Display and persistence

The flags precede **RESOLUTION**, followed by minimize, fullscreen and close. Resolution changes apply to the entire application after restart and are persisted in `einstellungen.json`; language is stored separately. Available resolution choices range from system default to 3840×2160. The layout scales from a 1240×820 logical base to fit the chosen pixel dimensions. F11 toggles fullscreen, Esc exits it. Closing a tool returns to the main menu; closing the main menu exits the program. Active operations may prevent closing or restarting.

## Architecture and computation

| Path | Content |
|---|---|
| `main.py`, `LETZ_FETZ_STARTEN.bat` | Entry point and Windows launcher |
| `letz_fetz/` | Qt interface, image processing, calculator, table import and batch processing |
| `letz_fetz/gui/language.py`, `en.json`, `web_en.json` | Language preference and UI translations (JSON files in `letz_fetz/gui/`) |
| `TerminTool/`, `LF_SHORTPROMPTS/` | Appointment and prompt tools; original launchers |
| `CALCULATOR/`, `TABLEVIEWER/` | Standalone browser applications |
| `LETZ_BOOKMARK/`, `LETZ_MP4_CONVERTER/`, `LETZ_BEDJ/` | Python backends and embedded web frontends |
| `REGELKATALOG.md`, `PRUEFBERICHT_INTEGRATION.md` | Project rules and historical integration report |

Integer division uses a single quotient/remainder calculation; table search scans the loaded data. Image previews use bounded parallel queues, and batch image processing uses separate worker processes. Computations do not use a result cache, persistent index or database; transient processing state, previews and media buffers remain necessary.

## Verification and limitations

Version 1.13.0: syntax checks passed for all 67 Python and 49 JavaScript files. Full interactive Qt/WebEngine/libmpv, visual localization and native drag-and-drop tests remain outstanding because the required Qt and libmpv dependencies are unavailable in the test environment. Complete coverage of dynamic translations and elimination of all runtime bottlenecks cannot be confirmed. No new test files are retained. The original historical report and benchmark measurements for version 1.12.2 remain in the German section; they are not new release measurements. Python packages and external media libraries are not bundled.

## Technical references

- [Qt WebEngine](https://doc.qt.io/qtforpython-6/overviews/qtwebengine-overview.html)
- [Qt Drag and Drop](https://doc.qt.io/qt-6/dnd.html)
- [Qt Internationalization](https://doc.qt.io/qt-6/internationalization.html)
- [MDN File drag and drop](https://developer.mozilla.org/en-US/docs/Web/API/HTML_Drag_and_Drop_API/File_drag_and_drop)
