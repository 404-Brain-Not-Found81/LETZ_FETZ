# LETZ_FETZ · Bildwerkstatt, Terminplanung, CALCULATOR & TABLEVIEWER

**Version 1.7.3** – Python-Anwendung mit sechs Startbuttons: drei Bildmodi, Terminverwaltung, CALCULATOR und TABLEVIEWER. Alle integrierten Tools verwenden native PySide6-Seiten im vollständigen LETZ_FETZ-Metalldesign.

---

## Änderungen in 1.7.3

* PROMPT GENERATOR vollständig aus Anwendung, Startmenü, Symbolen und mitgelieferten Daten entfernt.
* ICO als Ziel für BILDKONVERTER und KOMPRIMIERUNG & KONVERTER: sieben feste RGBA-Auflösungen, PNG-Eingangsprüfung, transparente Ränder bei nicht quadratischen Bildern.
* Termintool (Qt und Tk): Speichern und Laden von `Termine.txt` auf dem Benutzerdesktop; bestehende Projektdatei bleibt unverändert und dient nur beim ersten Wechsel als Lesequelle, sofern die Desktop-Datei fehlt.
* Bildkompression: weiterhin keine Sammlung früherer Kodierungen oder SSIM-Messwerte; nur laufende Stützstellen. ICO umgeht die Vollbild-SSIM-Suche, weil sich seine Auflösungen zwingend ändern.
* Keine Testdateien im Release.

## Funktionen

| Menüpunkt | Aufgabe |
|---|---|
| **BILDKOMPRIMIERUNG** | Dateigröße um **20 %, 50 % oder 80 %** reduzieren, sofern der Qualitätsschutz dies erlaubt; Format bleibt gleich. |
| **BILDKONVERTER** | Bild in **PNG, WEBP, JPEG, JPG oder ICO** umwandeln – mit maximaler Bildtreue; ICO mit sieben festen Größen. |
| **KOMPRIMIERUNG & KONVERTER** | Beides in einem Durchgang: umwandeln **und** auf 20/50/80 % Reduktion komprimieren (ICO: feste Größen haben Vorrang). |
| **TERMIN-TOOL** | Termine mit Kalender, Uhrzeit, Dauer, bis zu fünf Erinnerungen und Beschreibung verwalten; speichert kompatibel in `Termine.txt` auf dem Desktop. |
| **CALCULATOR** | Beliebig lange ganze Zahlen addieren, subtrahieren, multiplizieren und dividieren; verknüpfte Rechenschritte, Quotient und Rest, Kopieren. |
| **TABLEVIEWER** | Lokale CSV-/TXT-Dateien laden, Trennzeichen erkennen, Spalten ein-/ausblenden, paginieren, durchsuchen und zu Treffern springen. |

* Ordner ansteuern und **einzelne Bilder** oder den **ganzen Ordner** übernehmen.
* **Thumbnails** aller gewählten Bilder; Klick auf ein Bild wählt es ab bzw. wieder an, **ALLE AN / AUS** schaltet alle um.
* **LETZ_FETZ** startet die Bearbeitung.
* Ergebnisse landen im neuen Unterordner **`LETZ_FETZ_DONE`** des gewählten Ordners. Ausgangsbilder werden **nie gelöscht und nie überschrieben**.
* **Fortschrittsanzeige** mit Prozent, Anzahl, verstrichener Zeit und **Restzeit**.
* Abschlussmeldung **LETZ_FETZ_DONE** mit Button **ARCHIV**, der den Ordner `LETZ_FETZ_DONE` öffnet.
* Automatische Erkennung aller Threads, Bearbeitung mit **Threads − 1** parallelen Workern.

## Installation

Voraussetzung: **Python 3.10 oder neuer** (Windows, macOS, Linux). Das mitgelieferte TerminTool benötigt außerdem **tkinter** (standardmäßig in Windows-Python enthalten); die integrierte Bedienoberfläche verwendet ausschließlich PySide6.

```bash
pip install -r requirements.txt
```

| Bibliothek | Zweck |
|---|---|
| PySide6 | Oberfläche (Qt 6) |
| Pillow | Lesen/Schreiben aller Bildformate (libjpeg-turbo, libwebp, zlib-ng) |
| NumPy | Vektorisierte Bildmathematik |
| opencv-python-headless | SIMD-optimierte Fenstersummen für die Qualitätsmessung (SSIM) |

## Start

**Windows:** `LETZ_FETZ_STARTEN.bat` im Projektordner doppelklicken. Die BAT prüft Python ≥ 3.10 und startet die Anwendung ohne vorherigen zusätzlichen Bibliotheks-Importprozess. Fehlen Bibliotheken, wird beim Start ein Python-Fehler sichtbar; die BAT nennt den Installationsbefehl. Python und Abhängigkeiten werden nicht automatisch installiert.

**Terminal / plattformübergreifend:** `python -B main.py` (Windows alternativ `py -3 -B main.py`). Start aus dem Projektordner.

Das ursprüngliche TerminTool kann unabhängig über `TerminTool/start_termin_tool.bat` gestartet werden; beide Terminoberflächen verwenden dieselbe `Termine.txt` auf dem Desktop.

Die ursprünglichen HTML-Projekte (Design MASSEFFECT_128) sind vollständig in `CALCULATOR/` und `TABLEVIEWER/` enthalten und lassen sich optional weiterhin über ihre jeweilige `Rechner.html` im Browser starten. Die Python-Integration nutzt weder WebEngine noch WASM.

## Bedienung

1. **Menüpunkt wählen** – sechs Start-Buttons in zwei zentrierten Reihen (vier oben, zwei unten; 100 × 100 px Symbolfläche + Beschriftung). Für Termine **TERMIN-TOOL**, für Rechnungen **CALCULATOR**, für Tabellen **TABLEVIEWER** verwenden; für Bilder die ersten drei.
2. **Einstellungen** – je nach Menüpunkt *KOMPRESSION* (20 %, 50 %, 80 %) und/oder *ZIELFORMAT* (PNG, WEBP, JPEG, JPG, ICO).
3. **ORDNER / BILDER WÄHLEN** – im Auswahlfenster zum Ordner navigieren (Ordnerbaum, Pfadfeld, HOCH, START, BILDER, DESKTOP).
   * **AUSWAHL ÜBERNEHMEN**: markierte Bilder (Strg/Umschalt für Mehrfachauswahl, Doppelklick übernimmt ein Bild).
   * **GANZEN ORDNER ÜBERNEHMEN**: alle unterstützten Bilder des Ordners.
4. **Thumbnails prüfen** – Klick auf eine Kachel wählt das Bild ab (abgedunkelt, „ABGEWÄHLT“) oder wieder an.
5. **LETZ_FETZ** – Bearbeitung startet; Fortschritt und Restzeit laufen unten mit. Eingaben sind währenddessen gesperrt.
6. **LETZ_FETZ_DONE** – Zusammenfassung; **ARCHIV** öffnet den Ergebnisordner (auch später über den ARCHIV-Button der Werkstatt).

## Terminverwaltung (vierter Startbutton)

* **Integrierte PySide6-Oberfläche** im gleichen Schwarz-/Orange-/Metall-Design: **MENÜ** zurück zur Startseite, ohne die Bildfunktionen zu verändern.
* **Termin anlegen:** optionales Emoji (Standard 📆), Termintitel, Datum (`TT.MM.JJJJ`), Uhrzeit (`HH:MM`), Termindauer von 1 bis 10080 Minuten (Standard 5; frei eingeben oder aus Vorgaben wählen), Beschreibung und bis zu fünf Erinnerungen.
* **Eingabehilfen:** vollständiger Monatskalender mit Monat vor/zurück, Tagesauswahl und **HEUTE**; Uhrzeitpicker für Stunden und Minuten; je Erinnerungsfeld Auswahl von 1 bis 999 Minuten, Stunden, Tagen oder Wochen, mit **LEEREN**. Freitexteingaben und Erinnerungsvorgaben bleiben verfügbar.
* **Termine:** **HINZUFÜGEN**, Zeile in der Übersicht auswählen und **AKTUALISIEREN**, **AUSWAHL LÖSCHEN**, **ALLE LÖSCHEN** sowie **LEEREN**. Änderungen einzelner Termine aktualisieren nur die betroffene Tabellenzeile.
* **Speichern:** **SPEICHERN** schreibt die gesamte Liste atomar als UTF-8 mit BOM in `Termine.txt` auf dem Desktop. Maximal 100 Termine. Ohne Erinnerung wird automatisch „30 Minuten vorher“ ausgegeben. Die Datei wird beim nächsten Start wieder geladen, ältere Dateien ohne Termin-Dauer bleiben lesbar.
* **Wichtig:** Bearbeitungen bleiben bis zum Klick auf **SPEICHERN** nur in der Oberfläche. Die im Ausgangsarchiv vorhandene `TerminTool/Termine.txt` bleibt als unveränderte Lesequelle erhalten, wenn noch keine Desktop-Datei existiert. Eine vorhandene Desktop-Datei hat Vorrang; gespeichert wird ausschließlich auf dem Desktop. Unter Windows wird der tatsächliche Desktop über SHGetKnownFolderPath ermittelt, auch bei Umleitung (z. B. OneDrive). Auf anderen Systemen wird `~/Desktop` verwendet. Kein Cache, keine Indexdatei und keine Datenbank.

## CALCULATOR (fünfter Startbutton)

* **Eingaben A und B:** positive/negative Ganzzahlen als Dezimaltext, Leerzeichen und Zeilenumbrüche werden ignoriert. Auch mehr als 4300 Ziffern werden korrekt verarbeitet.
* **Operator:** Addition, Subtraktion, Multiplikation oder Ganzzahldivision. Division zeigt Quotient (in Richtung Null gerundet), Rest und Kontrollrechnung; Division durch 0 und fehlerhafte Eingaben werden gemeldet.
* **Schrittkette:** **SCHRITT HINZUFÜGEN** verbindet automatisch den exakten Zahlenwert des vorherigen Schritts mit dem nächsten, bei Division den Quotienten. Eingabeänderungen lösen eine Neuberechnung aus.
* **Buttons:** **ALLES NEU BERECHNEN**, **ALLES LEEREN**, je Schritt **ENTFERNEN** und **ERGEBNIS KOPIEREN**. **MENÜ** führt zur Startseite. Keine Zwischenergebnis-Speicherung.

## TABLEVIEWER (sechster Startbutton)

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

## Performance und Parallelisierung

* **Threads − 1:** Logische, für den Prozess verfügbare Threads werden erkannt (`os.process_cpu_count` bzw. Affinität). Das maximale Rechenbudget ist Threads − 1 (mindestens ein Worker). Bei einem Bildstapel laufen höchstens so viele Worker-Prozesse wie Bilder; bei weniger Bildern werden verbliebene Thread-Kapazitäten einschließlich Restverteilung ihren Suchaufträgen zugewiesen.
* **Echte Parallelität:** Bildstapel werden in Worker-Prozessen (Python-GIL umgangen) bearbeitet. Kompressionssuchen kodieren bei freien Kapazitäten mehrere Qualitätsstufen parallel in Threads. Die einzelnen Codec-Aufrufe und reine Konvertierungen können nicht garantiert alle logischen Threads zugleich auslasten; die Zahl bezeichnet eine Kapazitätsgrenze, keine zugesicherte CPU-Auslastung. Interne OpenCV-Threads sind bei der Komprimierung auf 1 begrenzt, damit sich verschachtelte parallele Aufträge nicht überbuchen.
* **Schneller Programmstart (v1.6.0):** Beim Start wird nur die Startseite erstellt. Bildwerkstatt, Termintool, CALCULATOR und TABLEVIEWER werden beim ersten Öffnen erstellt und danach innerhalb derselben Sitzung wiederverwendet. Die Engine und bildspezifische Module werden erst beim Auswählen und Bearbeiten geladen; die BAT startet ohne zusätzlichen Bibliotheks-Selbsttest. Dadurch verlagert sich der initiale Aufbau der Werkzeuge auf deren ersten Aufruf.
* **Bildkonvertierung (v1.6.0):** Unveränderte Formatübernahmen benötigen kein vollständiges Pixelladen mehr. Reine JPEG-Konvertierungen verwenden eine schnelle nicht-progressive Kodierung bei gleichbleibender JPEG-Qualitätsstufe und Metadatenübergabe. Bei einem libjpeg-Ausgabepufferfehler bei progressiver JPEG-Komprimierung wird die betroffene Stufe mit derselben Quantisierung sequenziell kodiert. Für andere Kompressionsfälle bleiben Suchalgorithmen und Qualitätsschutz unverändert.
* **ICO (v1.7.3):** Einmalige Vollbildskalierung statt sieben Vollbildskalierungen. Lokaler Median aus drei Durchläufen bei 4096 × 4096 RGBA: 0,275 s statt 1,846 s für die Skalierung (ca. 6,7-fach); keine allgemeine Laufzeitgarantie. Beim Schließen der Startansicht wird die Bildwerkstatt nicht mehr unnötig aufgebaut.
* **Thumbnails** werden mit Threads − 1 Threads parallel erzeugt; JPEGs werden per DCT-Skalierung schon beim Dekodieren verkleinert (bis zu 8× schneller).
* **Qualitätsmessung:** exakte Ganzzahl-Fenstersummen mit OpenCV (int32, verlustfrei), speicherschonend in Streifen – ~5× schneller als die reine NumPy-Variante (diese bleibt als Fallback enthalten).
* **PNG:** zlib-Stufe 7 für Echtfarbbilder (Stufe 9 ist ~3× langsamer bei nur ~1–4 % kleinerer Datei), Stufe 9 für Paletten-/Graustufenbilder.
* **Begrenzte Warteschlangen (v1.1.0):** Vorschaubilder und Bildaufträge erzeugen höchstens 2 × aktive Worker gleichzeitig als anstehende Futures. Das vermeidet unnötigen Speicherverbrauch bei sehr großen Bildordnern. Die bereits vorhandenen Worker-Anzahlen, Bildalgorithmen und Ausgabeergebnisse bleiben erhalten.
* **CALCULATOR (v1.2.0):** exakte Python-Ganzzahlarithmetik; Zwischenergebnisse werden direkt numerisch weitergegeben, ohne erneutes Parsen der Dezimalanzeige. Eine kurze Eingabeverzögerung bündelt Tastendrücke ohne Ergebnis-Cache.
* **TABLEVIEWER (v1.2.0):** Streaming-Einlesen statt vollständiger Byte-/Text-Kopien; Laden im Hintergrundthread. `QAbstractTableModel` rendert nur die aktuelle Seite ohne Zell-Widgets. Suche durchläuft bei jedem Aufruf alle Zeilen neu, ohne Index.
* **TABLEVIEWER-Zeilenumbruch (v1.3.0):** Textmessung mit Qt-Wortumbruch in C++; nur überlange Einzelwörter nutzen den zeichenweisen Umbruch. Die Zeilenhöhen werden direkt aus den Seitendaten in Zeitscheiben von max. 12 ms berechnet (sichtbare Zeilen zuerst, Ansicht bleibt verankert) und Größenänderungen werden gebündelt. Gemessen (500 Zeilen × 20 Spalten, jede Zelle umbrochen): längste Blockade der Oberfläche ≈ 20–26 ms statt ≈ 1,6 s bei der zellweisen Qt-Höhenberechnung. Jede Berechnung erfolgt vollständig neu, ohne Cache.
* **Oberfläche bleibt während Bildbearbeitung bedienbar:** Laden und Bearbeiten laufen in Hintergrund-Threads.
* **Ohne Cache, ohne Index, ohne Datenbank:** Jede Berechnung wird bei jedem Lauf vollständig neu durchgeführt; es werden keine Ergebnisse oder Vorschaubilder gespeichert. Gespeichert werden nur die gewählte AUFLÖSUNG (`einstellungen.json`) und Terminlisten. Keine berechneten Ergebnisse werden zwischengespeichert.

## Projektstruktur

```
LETZ_FETZ/
├── main.py                 Einstiegspunkt
├── LETZ_FETZ_STARTEN.bat    Windows-Startdatei
├── requirements.txt        Abhängigkeiten
├── README.md               diese Dokumentation
├── REGELKATALOG.md         verbindliche Projektregeln inkl. Design-Regeln (Abschnitt 20)
├── einstellungen.json      (entsteht erst nach Wahl einer AUFLÖSUNG)
├── letz_fetz/
│   ├── config.py           Konstanten (Stufen, Formate, Qualitätsschutz, Thread-Erkennung)
│   ├── quality.py          SSIM-Qualitätsmessung, JPEG-Qualitätsschätzung
│   ├── imaging.py          Laden, Formatvorbereitung, Encoder-Leitern, Thumbnails
│   ├── compressor.py       Suche der optimalen Kodierung (Zielgröße + Qualitätsschutz)
│   ├── processor.py        Bearbeitung eines Bildes (läuft im Worker-Prozess)
│   ├── batch.py            Verteilung auf Threads − 1 Worker-Prozesse, Zusammenfassung
│   ├── files.py            Bilder finden, Ausgabenamen planen, sicheres Schreiben
│   ├── progress.py         Fortschritt und Restzeit
│   ├── display.py          AUFLÖSUNG: Skalierungsrechnung, Speichern/Laden der Einstellung
│   ├── masseffect_calc.py  Python-Ganzzahlberechnungen des CALCULATOR
│   ├── masseffect_table.py CSV-/TXT-Parser des TABLEVIEWER, Erkennung von Trennzeichen
│   └── gui/
│       ├── app.py          Start der Qt-Anwendung
│       ├── theme.py        Design-System (Schwarz/Orange/Metall, Texturen, Nieten)
│       ├── icons.py        Vektor-Symbole
│       ├── widgets.py      animierte Buttons, Start-Kacheln, Fortschrittsbalken, Thumbnail-Kacheln
│       ├── frameless.py    Fenster mit Titelleiste (AUFLÖSUNG /) MIN / VOLLBILD / SCHLIESSEN
│       ├── dialogs.py      Ordner-/Bildauswahl, LETZ_FETZ_DONE, Meldungen, AUFLÖSUNG
│       ├── workers.py      Hintergrund-Threads (begrenzte Thumbnail-Auftragswarteschlange)
│       ├── termin_page.py  integrierte Terminverwaltung samt Dialogen
│       ├── masseffect_pages.py  CALCULATOR- und TABLEVIEWER-Oberflächen im Metalldesign
│       └── main_window.py  Startseite mit 6 Buttons, Werkstatt, AUFLÖSUNG, SCHLIESSEN-Verhalten
├── TerminTool/              TerminTool mit Desktop-Speicherung
│   ├── termin_tool.py      gemeinsame Terminlogik und ursprüngliche Tk-Oberfläche
│   ├── Termine.txt         unveränderte Altdatei (nur Lese-Fallback)
│   ├── start_termin_tool.bat
│   ├── README.txt
│   └── PRUEFBERICHT.txt
├── CALCULATOR/            vollständige ursprüngliche HTML-/JS-Rechnerquellen
│   ├── Rechner.html
│   ├── css/  js/  assets/
│   └── README.md
└── TABLEVIEWER/           vollständige ursprüngliche HTML-/JS-Tabellenquellen
    ├── Rechner.html
    ├── css/  js/  assets/
    └── README.md
```

## Restzeit-Berechnung

Gewichtet wird mit der Pixelanzahl (Rechenaufwand ∝ Pixel), nicht mit der Bildanzahl:
Durchsatz `r = fertige Pixel / verstrichene Zeit`, Restzeit `= offene Pixel / r`. Zwischen zwei Meldungen läuft die Anzeige live herunter.

## Tests

**Prüfstatus Version 1.7.3:** 30 bestehende Projekttests bestanden, 12 Qt-Tests mangels PySide6 übersprungen, 4 Tests mit Bezug zum entfernten Werkzeug nicht ausgeführt. Separat 12 TerminTool-Tests bestanden, 2 Tk-Tests mangels Display übersprungen. 24 ICO-Erfolgs-/Fehlerfälle einschließlich RGBA-, Paletten- und tRNS-PNG, sämtlicher sieben Icon-Größen, Verzeichnis-/PNG-Blöcke und pixelidentischer verlustfreier Nachkompression bestanden. Desktop-Schreib-/Leseabläufe mit Altdaten-Fallback und Windows-API-Aufruf mit simuliertem umgeleitetem Pfad geprüft. Python-/JavaScript-Syntax, Startmenüstruktur und Archivinhalt geprüft. Kein realer Windows-Start, keine echte Qt-/Tk-Bedien- oder Sichtprüfung; keine vollständige projektweite Performance-Messung. Die Testdateien werden nicht mitgeliefert.

Geprüft werden u. a.: Bild-Engine und begrenzte Warteschlangen, Termin-Serialisierung und Qt-Funktionen, CALCULATOR-Rechenoperationen samt Vorzeichen/Rest und 6000-stelligen Zahlen, CSV-Trennzeichen/Quotes/Encodings, Tabellenmodell, Spaltenauswahl, Accordion, Seitennavigation, Trefferdialog, asynchrones Laden, Auflösungsrechnung/-speicherung, AUFLÖSUNG-Button und -Dialog, SCHLIESSEN-Verhalten aller Tools sowie mehrzeilige TABLEVIEWER-Darstellung ohne Scrollbalken.

**Historischer Prüfstatus Version 1.3.0:** 43/43 automatische Projekttests erfolgreich (34 bestehende + 9 neue für AUFLÖSUNG, SCHLIESSEN-Verhalten und TABLEVIEWER-Umbruch); TerminTool-Fachtests 12/12 erfolgreich, 2 Tk-GUI-Tests mangels Displayserver übersprungen. Unter Linux (Python 3.12, PySide6 6.12, Offscreen-Modus mit simuliertem 2560 × 1440-Bildschirm) zusätzlich geprüft: echter Start über `main.py` mit gespeicherter Auflösung 1600 × 900 (Fenster exakt 1600 × 900 physische Pixel), 1920 × 1080 und 1280 × 720 gerendert und visuell geprüft, Neustart startet einen Prozess mit ursprünglicher Umgebung im Projektordner. Die HTML-Projekte `TABLEVIEWER/` und `CALCULATOR/` wurden in Chromium geprüft (Titel, Laden, kein horizontaler Überlauf, kein Scrollbalken, SEITENANFANG/SEITENENDE, keine Konsolenfehler). Die Windows-BAT wurde nur statisch geprüft; ein echter Windows-Starttest war nicht möglich. `PRUEFBERICHT_INTEGRATION.md` dokumentiert den historischen Stand 1.1.0.

**Prüfstatus Version 1.6.0:** 46 Projekttests ausgeführt: 32 bestanden, 14 wegen nicht verfügbarer PySide6-Laufzeit übersprungen. Projekt- und Datenpfade sowie Encoding-Prüfungen zusätzlich geprüft; Benchmark der Importzeit ohne Qt und Bildkonvertierung mit großen Dateien durchgeführt (lokale Messungen, keine generelle Geschwindigkeitsgarantie). Ein vollständiger visueller und interaktiver Test von Startansicht und Navigation ist wegen fehlender PySide6-Laufzeit nicht möglich. Ein realer Windows-BAT-Starttest wurde nicht durchgeführt. Die vorhandenen Quelldaten und GUI-Designmodule wurden nicht verändert.

## Bekannte Einschränkungen

* Animierte GIF/WEBP: Beim Konvertieren wird das erste Bild verwendet; beim Komprimieren im selben Format wird die Datei unverändert übernommen (Animation bleibt erhalten).
* 16-Bit-Farbbilder (48/64 Bit) liest Pillow mit 8 Bit pro Kanal.
* HEIC/AVIF werden nicht unterstützt.
* Ordner werden nicht rekursiv durchsucht (nur Bilder direkt im gewählten Ordner).
* Die Qt-Oberfläche wurde in früheren Versionen unter Linux im Offscreen-Modus geprüft; für Version 1.7.3 war kein Qt-Laufzeittest möglich. Ein Windows-Starttest einschließlich BAT und ursprünglicher Tk-Oberfläche steht noch aus.
* AUFLÖSUNG: Die Skalierung wird erst nach einem Neustart wirksam (Qt-Vorgabe). Auf einem echten Windows-Desktop mit Systemskalierung ≠ 100 % noch nicht geprüft.
* TABLEVIEWER: Die Spalten teilen sich die Fensterbreite automatisch und lassen sich nicht mehr von Hand verbreitern (Voraussetzung für die Ansicht ohne Scrollbalken).
* Interne Python-Namen (`masseffect_calc.py`, `masseffect_table.py`, `masseffect_pages.py`, `MODE_MASSEFFECT_*`) wurden zur Wahrung der Schnittstellen nicht umbenannt; sichtbar ist überall CALCULATOR / TABLEVIEWER.

## Versionsstand

| Version | Änderung |
|---|---|
| 1.7.3 | ICO in beiden Konvertierungsmodi, Desktop-Speicherort, Entfernung des Prompt-Generators, sechs Startbuttons, keine Testdateien |
| 1.7.2 | Keine Kodierungs-/Messwertsammlung, Release ohne Testdateien |
| 1.6.0 | Schnellstart durch bedarfsgerecht erzeugte Werkzeugseiten und verzögerte Bildbibliotheksimporte; schnellere unveränderte Formatübernahme und reine JPEG-Konvertierung; JPEG-Fallback bei libjpeg-Pufferfehler; gleichmäßige Thread-Verteilung und vermiedene OpenCV-Überbuchung |
| 1.3.0 | MASSEFFECTCALC → CALCULATOR und MASSEFFECTTABLEVIEW → TABLEVIEWER umbenannt (Oberfläche, Ordner, HTML-Projekte, Doku); TABLEVIEWER zeigt lange Werte vollständig und mehrzeilig ohne Scrollbalken (Qt und HTML); Button AUFLÖSUNG mit gespeicherter, projektweiter Skalierung und Neustart; SCHLIESSEN in einem Tool kehrt zur Hauptansicht zurück; Zeilenhöhen-Berechnung ohne Blockade der Oberfläche; Tests ergänzt |
| 1.2.0 | MASSEFFECTCALC und MASSEFFECTTABLEVIEW als fünfte und sechste native PySide6-Seite im LETZ_FETZ-Design integriert; originale HTML-/JS-Quellen beigelegt; Streaming-Einlesen, paginiertes Tabellenmodell, exakte Rechenschritte und Tests ergänzt |
| 1.1.0 | TerminTool als vierter Startbutton mit Qt-/Metalldesign integriert (sämtliche Eingaben, Auswahl- und Speichermöglichkeiten), ursprüngliches TerminTool erhalten, Windows-BAT ergänzt, Warteschlangen von Thumbnails und Bildverarbeitung begrenzt, Tests und Dokumentation ergänzt |
| 1.0.0 | Erstversion: Bildkomprimierung (20/50/80 % mit Qualitätsschutz), Bildkonverter (PNG/WEBP/JPEG/JPG), Kombi-Modus, Ordner-/Bildauswahl, Thumbnails mit Abwahl, LETZ_FETZ, Fortschritt mit Restzeit, LETZ_FETZ_DONE + ARCHIV, Threads − 1 parallel, Design-Regeln im Regelkatalog |
