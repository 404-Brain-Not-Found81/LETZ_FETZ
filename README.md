# LETZ_FETZ · Bildwerkstatt, Terminplanung, CALCULATOR, TABLEVIEWER, LF_SHORTPROMPTS, LETZ_BOOKMARK, LETZ MP4 CONVERTER & LETZ BEDJ

**Version 1.12.1** – Python-Anwendung mit zehn Startbuttons. LETZ BEDJ ist als **BETA_V0.7.1** gekennzeichnet. BOOKMARK, MP4 CONVERTER und BEDJ verwenden eingebettete HTML-Oberflächen im LETZ_FETZ-Metalldesign.

---

## Änderungen in 1.12.1 – BEDJ libmpv-Ausrichtungskorrektur

* Die native libmpv-OpenGL-Ausgabe setzt für die FBO-Renderziele jetzt explizit die Y-Achsen-Korrektur der offiziellen Render-API. Dadurch werden MP4-Videos in den eingebetteten BEDJ-Deckflächen, der zentralen Programmansicht sowie den nativen Zusatzfenstern nicht mehr kopfstehend dargestellt.
* Geändert wurde ausschließlich die betroffene libmpv-Renderkette. Bedienoberfläche, Design, Playlist-, Deck- und Crossfade-Logik bleiben unverändert.
* Prüfstatus: Python-Syntax der betroffenen BEDJ-/GUI-Dateien erfolgreich. Native Qt-/libmpv-/Windows-Ausführung war in der Prüfumgebung weiterhin nicht möglich; die Korrektur stützt sich zusätzlich auf die offizielle mpv-Render-API- und Qt-OpenGL-Dokumentation.
* Quellen: [libmpv Render-API](https://github.com/mpv-player/mpv/blob/master/include/mpv/render.h), [Qt QOpenGLTextureBlitter](https://doc.qt.io/qt-6/qopengltextureblitter.html).

## Änderungen in 1.12.0 – native BEDJ-Wiedergabe mit libmpv

* Zwei native libmpv-Instanzen öffnen die lokalen MP3-/MP4-Originaldateien unmittelbar. Qt WebEngine bleibt für die vorhandene Bedienoberfläche; QWebChannel überträgt Steuerbefehle, Zustände und Geometrie, keine Audio-/Videodaten. Der lokale HTTP-Server liefert weiterhin Oberfläche, Import-, Metadaten-, Cover- und Waveformfunktionen; der integrierte Medienpfad ist gesperrt. Der Standalone-Browserstart bleibt mit direkter, codecabhängiger Originalwiedergabe erhalten.
* VP8/Opus-Neukodierung, MediaSource-Pufferverwaltung und die festen 720p-/30-FPS-Grenzen entfallen. Native OpenGL-Ausgaben teilen die je Deck erzeugte Textur; zentrale Ansicht, Crossfade und zusätzliche Player-Fenster benötigen keine separate Mediendekodierung. Die Ausgabegröße richtet sich nach der größten sichtbaren physischen Ausgabefläche, Originalabmessungen und GPU-Texturgrenze. Das vorhandene HTML-/Metall-Design, die Deck-/Playlist-Steuerung und das Badge BETA_V0.7.1 bleiben im Quellcode erhalten. Die zusätzlichen Player sind native Qt-Fenster.
* Hardwaredekodierung wird automatisch versucht; Windows verwendet `hwdec=auto-copy`, da Qt-Desktop-OpenGL keine allgemeine direkte D3D11-Interop garantiert. Dieser Pfad kann eine Kopie über den Arbeitsspeicher enthalten; bei nicht unterstützten Codecs/Treibern ist Softwaredekodierung möglich. Kein Versprechen für Zero-Copy, beliebige Auflösungen oder garantierte Bildrate. Native Decoderpuffer sind erforderlich; keine persistente Medienkopie, kein Berechnungscache, Index oder Datenbank. Das vorhandene CPU-Budget pro Deck gilt für Software-Videodekodierung; interne Decoder-/GPU-Threads sind keine harte globale CPU-Grenze. Waveformanalysen werden beim Laden zugunsten der Wiedergabe zurückgestellt. Dauerermittlung bevorzugt Mutagen und nutzt bei Bedarf FFprobe.
* **Einmalige Installation:** Eine zur Python-Architektur passende libmpv-Bibliothek (Client API 2, Windows meist 64 Bit) über [mpv Installation](https://mpv.io/installation/) beziehen, komplett entpacken und über **LIBMPV** im BEDJ-Werkzeugkopf die DLL auswählen oder `libmpv-2.dll` samt erforderlichen Begleitbibliotheken in `LETZ_BEDJ/libmpv/` ablegen. Alternativ ist `LETZ_LIBMPV` als Umgebungsvariable oder eine systemweit installierte libmpv-Bibliothek möglich. Die DLL ist nicht Bestandteil des ZIP; `mpv.exe` allein genügt nicht. FFmpeg bleibt für Waveform/FFprobe-Fallback erforderlich, nicht für die direkte libmpv-Wiedergabe. Bei fehlender Bibliothek wird eine konkrete Meldung angezeigt, kein HTML-Streaming-Fallback.
* Prüfstatus: simulierte libmpv-C-Schnittstelle und isolierte Browseroberfläche mit simuliertem Qt-WebChannel: zwei Decks, Import, Play/Pause/Stop, Seek, schnelle Medienwechsel, Ende/Neustart und Player-Schaltflächen. Mit echten MP3-/MP4-Dateien: HTTP-Import, Dauer, Waveform, unveränderte Originale und Sperre der integrierten Medien-URLs. Mangels PySide6/libmpv in der Prüfumgebung sind native GUI, OpenGL-Komposition, Crossfade-Ausgabe, tatsächlicher Videostart, Audio und Windows-GPU-Leistung nicht end-to-end bestätigt. Keine vergleichbaren Leistungsbenchmarks zur nativen Ausgabe.
* Quellen: [mpv Handbuch](https://mpv.io/manual/stable/), [libmpv Render-API](https://github.com/mpv-player/mpv/blob/master/include/mpv/render.h), [Qt QOpenGLWidget](https://doc.qt.io/qt-6/qopenglwidget.html), [Qt WebChannel](https://doc.qt.io/qt-6/qtwebchannel-index.html).

## Historische Änderungen in 1.11.2 – BEDJ MP4-Livestream (ersetzt)

* Der in 1.11.1 eingeführte vollständige WebM-Konvertierungsschritt vor dem Start wurde entfernt. Direkt unterstützte MP4 und MP3 werden unverändert aus der Originaldatei über HTTP-Bytebereiche wiedergegeben. Auch das vollständige Vorladen kleiner Standby-MP4 wurde entfernt. Bei Codecfehlern bzw. einem nicht innerhalb von 1,8 Sekunden erfolgreichen direkten Play-Aufruf wechselt MP4 zum laufenden Kompatibilitätsstream.
* Bei fehlender proprietärer Codec-Unterstützung liest FFmpeg die Originaldatei fortlaufend und sendet VP8-Video und (falls vorhanden) Opus-Audio über getrennte HTTP-Streams an zwei MediaSource-Buffer mit gemeinsamer Zeitachse. Dadurch entfällt die vollständige Vorabkonvertierung und der in der Browserprüfung festgestellte WebM-Zeitstempelfehler bei gemischten Spuren. Der Wiedergabepuffer wird rollierend begrenzt (Ziel ca. 8 Sekunden voraus; zusätzlich systembedingte Transportpuffer). Außerhalb des Puffers startet FFmpeg per Eingabeseek direkt an der gewünschten Position. Alte Streamaufträge werden bei schnellen Wechseln zuverlässig verworfen und Prozesse beim Entladen beendet. Keine temporären Videodateien, keine persistente Medienkopie, kein Berechnungscache, kein zusätzlicher Index, keine Datenbank.
* Voraussetzungen des Kompatibilitätswegs: ausgewählter FFmpeg-Ordner, FFmpeg mit libvpx/libopus und Qt WebEngine mit MediaSource/VP8/Opus. Die Ersatzkodierung ist verlustbehaftet, maximal 1280 × 720 Pixel (Seitenverhältnis erhalten, keine Hochskalierung), damit laufende Videokodierung weniger CPU benötigt. Direkte Originalwiedergabe bleibt in Originalqualität. Die Wiedergabe wartet nicht auf laufende Waveformaufträge; bei Streamwechsel werden laufende Analysen abgebrochen und bei Medienbereitschaft wieder angefordert. Das bestehende Deck-Threadbudget dient als Richtwert; getrennte Audio-/Videoprozesse und Codec-interne Threads können bei kleinen Budgets die rechnerische Grenze überschreiten. Bei einer nicht in 15 Sekunden dekodierbaren Streamquelle erscheint ein Fehler statt einer unbegrenzten Wartephase.
* Prüfergebnisse (Linux, isoliertes Chromium mit echten inkrementell vom lokalen HTTP-Server gelieferten FFmpeg-Daten über Testbrücke, keine native Qt-Ausführung): Start eines 36-Sekunden-H.264/AAC-MP4 bis über 0,2 s abgespielte Medienzeit in 0,693 s; Positionssprung zu 27 s bis über 27,15 s in 0,733 s; Start einer logisch 5.371.905.517 Byte großen MP4-Datei in 0,725 s (36 s Nutzvideo plus sparse ISO-BMFF-Füllbereich; kein Test mit 5 GiB tatsächlicher Videonutzlast). Parallelbetrieb mit stummem MP4 und MP3, Pause/Weiter, Stop/Neustart, schnelle Positionswechsel, sichtbarer Live-Canvas, HTTP-Bytebereiche, SHA-256 der Originaldatei und Prozessfreigabe geprüft. Keine JS-Laufzeitfehler in diesem Durchlauf. Keine Garantie für beliebige Codecs, Auflösungen, Datenträger, Hardware oder exakt verzögerungsfreien Start. Native Qt-/Windows-Wiedergabe und hörbare Audioausgabe sind hier weiterhin nicht direkt geprüft.
* Quellen: [Qt WebEngine Codecs](https://doc.qt.io/qtforpython-6/overviews/qtwebengine-features.html), [W3C Media Source Extensions](https://www.w3.org/TR/media-source-2/), [W3C WebM Byte Stream Format](https://www.w3.org/TR/mse-byte-stream-format-webm/), [FFmpeg Formats](https://ffmpeg.org/ffmpeg-formats.html).

## Historische Änderungen in 1.11.1 – BEDJ MP4-Wiedergabe (durch 1.11.2 ersetzt)

* Qt WebEngine unterstützt MP4 je nach Build nur mit den erforderlichen proprietären Codecs. BEDJ prüft die AVC/AAC-Unterstützung; bei fehlender Unterstützung oder einem tatsächlichen Dekodier-/Quellfehler wird mit dem vorhandenen FFmpeg automatisch eine VP8/Opus-WebM-Wiedergabequelle erzeugt. Direkt abspielbare MP4 und MP3 behalten ihren bisherigen Pfad. MP4 ohne Audiospur ist ebenfalls möglich.
* Der Kompatibilitätsmodus erhält beide Decks, Playlist, Positionsregler, Video-Canvas und Player-Architektur. Play wartet auf die Vorbereitung; Pause/Stop können den Start verhindern. MP4-Playlistdauer wird bei vorhandenem FFprobe direkt ermittelt. Die Ersatzquelle unterstützt HTTP-Bytebereiche und Positionssprünge. Die Originaldatei wird nicht verändert.
* FFmpeg muss wie bisher lokal ausgewählt sein, mit den Encodern libvpx und libopus. Bei inkompatiblen MP4 muss das Video zunächst vollständig in eine temporäre, suchbare WebM-Wiedergabequelle umgewandelt werden (zusätzliche Wartezeit, temporärer Speicherbedarf und verlustbehaftete Ersatzkodierung). Es handelt sich ausschließlich um die jeweils aktive Wiedergabequelle, nicht um einen wiederverwendbaren Berechnungscache; sie wird bei Deckwechsel, Videoende oder Sitzungsende entfernt. Nach einem Prozessabsturz kann das Betriebssystem-Tempverzeichnis Reste enthalten. Keine Datenbank und kein zusätzlicher Suchindex. Das vorhandene Threadbudget und die Analyse-Slots werden auch bei der Vorbereitung verwendet; tatsächliche CPU-Auslastung hängt vom Codec ab.
* Geprüft: H.264/AAC und H.264 ohne Audiospur parallel zu VP8/Opus bzw. VP8 umgewandelt, HTTP-MIME/Bytebereiche/HEAD, Dekodierung und Seek über HTTP, FFprobe-Dauer, Originaldatei unverändert, Freigabe und Abbruch. Isolierter Chromium-Test mit simuliert fehlendem MP4-Codec und simuliertem Quellenfehler, echter WebM-/MP3-Dekodierung aus den vom Server gelieferten Bytes, paralleler Wiedergabe, Positionsregler, Play/Pause/Stop/Wiederstart, Video-Canvas und Freigabe. Die HTTP-Anbindung wurde separat geprüft, da direkte Browsernavigation lokal blockiert ist. Native Qt-/Windows-Wiedergabe, hörbare Audioausgabe und separate Player sind nicht end-to-end geprüft (PySide6 nicht verfügbar).
* Quellen: [Qt WebEngine Features](https://doc.qt.io/qtforpython-6/overviews/qtwebengine-features.html), [FFmpeg](https://ffmpeg.org/ffmpeg-all.html).

## Historische Änderungen in 1.11.0

* LETZ BEDJ (geliefertes Original 0.1.10) als zehnte Werkzeugseite mit eigenem Kopfhörer-Symbol und Beta-Badge integriert. Startübersicht 4 + 3 + 3 Kacheln, MENÜ/SCHLIESSEN wie bisher. Lokaler, bedarfsgerecht gestarteter HTTP-Server; native Qt-Datei- und Ordnerauswahl, Off-the-record-Webprofil ohne HTTP-Cache.
* Badge **BETA_V0.7.1** auf der Startkachel, im Werkzeugkopf, Fenster-/Seitentitel, im BEDJ-Header, in der Navigation, im Footer und in separaten Playern. Das Original-Logo, die zwei Decks, Medienbibliothek, Playlist, Übergänge, Waveformen, Bild-in-Bild und Tab-Player sind im Quellcode erhalten. Qt erhält einen separaten gleichursprünglichen Player und ein Always-on-top-Fenster als PiP-Ersatz; der ursprüngliche Browserstart bleibt möglich. SEEMOVIE ist weiterhin der bereits im gelieferten Original vorhandene funktionslose Platzhalter.
* Zentrales Arbeitsbudget `max(1, verfügbare logische Threads − 1)`: BOOKMARK verwendet nicht mehr die Hälfte; MP4 CONVERTER hat weder eine feste Zehnergrenze noch eine manuelle Drosselung. Wartende MP4-Analysen sind auf zwei Futures pro Worker begrenzt. BEDJ nutzt ein affinitätsbezogenes Budget; die beiden Decks teilen den FFmpeg-Dekodieranteil, auch bei ungeradem Budget. UNC-Medienimporte und FFmpeg-Validierung nutzen parallele Worker. Lokale Ordner werden schneller direkt per scandir/Stat eingelesen.
* CALCULATOR: exakte Divide-and-conquer-Dezimalkonvertierung oberhalb des Python-Ziffernlimits, Division mit divmod. TABLEVIEWER: Trennzeichenerkennung untersucht nur die ersten 50 relevanten Zeilen, statt die ganze Eingabe zu zerlegen; CSV-Zellen werden nur einmal getrimmt. BEDJ: vektorisierte Kanalmaxima. Bildstapel: Windows-Prozesspoolgrenze und Abbruchreihenfolge korrigiert.
* Keine zusätzlichen Berechnungs-Caches, Suchindizes oder Datenbanken. Laufende Rechenergebnisse, Medienpuffer und UI-Zustände bleiben als notwendiger Arbeitszustand erhalten. Keine Testdateien im Download.

### Grenzen der Thread-Vorgabe

Das Budget ist pro parallelisierbarem Werkzeug festgelegt; es bedeutet nicht, dass jeder Rechenschritt tatsächlich alle Worker auslastet. Qt-/DOM-Operationen, verknüpfte Ganzzahlrechnungen, kleine Textsuchen, Terminoperationen und einzelne Audio-/Bildcodec-Aufrufe bleiben soweit nötig seriell. Erzwungene Parallelität kann langsamere Ergebnisse erzeugen (lokaler Dateizugriff im Vergleichstest). Python ProcessPoolExecutor ist auf Windows auf 61 Prozesse je Pool begrenzt; das Bildwerkzeug verteilt dort zusätzliche Kapazität soweit möglich auf die Kompressionssuche. Mehrere gleichzeitig aktive Werkzeuge teilen sich die Betriebssystemressourcen; ein globaler CPU-Scheduler wurde nicht eingeführt. Eine garantiert vollständige Engpassfreiheit oder exakt Threads − 1 tatsächliche Auslastung auf jedem System ist nicht nachgewiesen.

### Prüfstatus 1.11.0

Linux, Python 3.13, 5 verfügbare logische Threads, Budget 4. Echte MP3-/MP4-Dateien: HTTP-Ressourcen, Datei-/Ordnerimport, FFmpeg-Auswahl, vollständiges Streaming und Byte-Range, Logo-Ersatz, zwei parallele Wellenformanforderungen (je 1.000 Werte exakt gleich zum Original), Abbruch-API und ungültige Signatur geprüft. MP4 CONVERTER: fünf echte Konvertierungen, Spitzenparallelität vier, Ablehnung manueller Unterschreitung. BOOKMARK: 40 HTTP-Importe mit vier Workern. CALCULATOR: exakte Werte bis 100.000 Stellen und Operatoren einschließlich Vorzeichen; TABLEVIEWER: identische Zeilen und Trennzeichen bei 200.000 Datenzeilen. BEDJ-Ordnerimport: identische 1.201 Medienrecords einschließlich symbolischer Links. Isolierter Chromium-Test (simulierte HTTP-API/Dateidialoge und ersetzte Medien-URLs, tatsächlich dekodierte MP3): Dateiimport, Deck A, Play/Pause/Stop, Playlist, Übergangsmodus, Header, Navigation, Tab-Player-Aufruf, Leeren, Badge sowie sechs Fensterbreiten von 320 bis 1920 px ohne horizontalen Überlauf. Keine JS-Laufzeitfehler in diesen Testfällen. Keine native Qt-, Windows-, PiP-/Popup- oder hörbare Audio-End-to-End-Prüfung: PySide6 nicht verfügbar; direkter Chromium-Aufruf lokaler HTTP-URLs administrativ blockiert. Qt-Mediencodecs hängen vom installierten Qt-Build ab; der ursprüngliche Browserstart ist als Alternative vorhanden.

| Vergleichstest (Median, lokal) | Vorher | Nachher |
|---|---:|---:|
| CALCULATOR: 100.000 Dezimalstellen einlesen | 76,02 ms | 12,78 ms |
| CALCULATOR: 100.000 Dezimalstellen ausgeben | 264,22 ms | 23,09 ms |
| TABLEVIEWER: Trennzeichen, 200.000 Zeilen | 11,92 ms | 0,19 ms |
| BEDJ: Stereo-Kanalmaxima (90 s, 24 kHz) | 88,73 ms | 2,44 ms |
| BEDJ: lokaler Ordnerimport, 1.201 Records | 24,79 ms | 6,60 ms |

Die Werte betreffen die genannten Teiloperationen, nicht die Gesamtzeit aller Werkzeuge. Quellen: [Qt WebEngine](https://doc.qt.io/qtforpython-6/PySide6/QtWebEngineCore/QWebEnginePage.html), [Python concurrent.futures](https://docs.python.org/3/library/concurrent.futures.html), [FFmpeg](https://ffmpeg.org/ffmpeg.html). 46 externe Regressionstests: 29 bestanden, 14 mangels PySide6 übersprungen, drei bekannte Alt-Abweichungen (52 statt 54 Prompt-Kategorien, fehlende historische Favicons, bewusst nicht ausgelieferte Testdatei). Vollständige Engpassfreiheit ist nicht belegt.

## Historische Änderungen in 1.10.0

* LETZ MP4 CONVERTER als neunte, bedarfsgerecht erzeugte Werkzeugseite integriert. Startübersicht 3 × 3, 100 × 100 px Symbolfläche je Kachel; bei geringer Fensterhöhe scrollbar. MENÜ/SCHLIESSEN führen zurück zur Startansicht.
* Beide Originalbereiche MP4_TO_MP3 und MP3_TRIMMER mit sämtlichen Bedienelementen übernommen; Qt-Dateidialoge für FFmpeg, Einzel-/Mehrfachauswahl, rekursive Ordner und MP3. Lokaler HTML-/Python-Server im selben Hauptfenster, kein externer Browser erforderlich.
* Metallpaletten, Schriften, orangefarbene Akzente, kompakte Buttons und responsive Anordnung an LETZ_FETZ angepasst. Die ursprüngliche eigenständige Startmöglichkeit bleibt erhalten.
* Wellenform-Extrema mit NumPy vektorisiert (exakte Werte, identisch zur bisherigen Array-Auswertung), Validierung bereits importierter FFmpeg-Dateien in den Hintergrund verschoben, Statuspolling außerhalb der sichtbaren Werkzeugseite pausiert. Laufende Audioaufträge dürfen im Hintergrund weiterarbeiten; Beenden während laufender Audioaufträge wird verhindert.
* Keine zusätzlichen Berechnungs-Caches, Suchindizes oder Datenbanken. Qt-Webprofil ohne HTTP-Cache; für die Anzeige werden ausschließlich aktuelle Sitzungsdaten gehalten. Mutagen 1.47.0 als zusätzliche Hauptprojekt-Abhängigkeit.

## Historische Änderungen in 1.9.0

* LETZ_BOOKMARK aus dem gelieferten Archiv als achte Werkzeugseite integriert (unten rechts). Vorhandene MENÜ- und SCHLIESSEN-Navigation, MetalButton, Plate und Vektorsymbol; vier Kacheln je Reihe mit 100 × 100 px Symbolfläche.
* Originale HTML-/JavaScript-Bedienung und Python-Import-/Exportlogik bleiben erhalten. Qt WebEngine rendert die Seite im Hauptfenster; es wird kein externer Browser benötigt. Eigene integrierte CSS-Regeln verwenden LETZ_FETZ-Farben und kompakteren Header. Separater Originalstart weiterhin möglich.
* Lokaler HTTP-Server wird erst beim ersten Aufruf auf einem freien Loopback-Port gestartet; beim Menüwechsel bleibt der Arbeitsstand im RAM erhalten, beim Beenden wird die Sitzung beendet. Kein persistentes WebEngine-Profil, HTTP-Cache ausdrücklich deaktiviert, keine Datenbank, kein Suchindex und kein Berechnungscache. Export über einen Speicherdateidialog; Quell-HTML bleibt unverändert.
* Datei- und Ordner-Accordions ändern nur den betroffenen Teilbaum; reine Auswahl erzeugt keine neuen Karten und löst keine Duplikatberechnung aus. Zielordnerwahl traversiert die Baumstruktur direkt; beim Verschieben werden ausgeschlossene Unterbäume nicht besucht. Bei Datenänderungen wird die sichtbare Zielstruktur weiterhin vollständig aus dem aktuellen Datenbestand aufgebaut und die Duplikatberechnung frisch ausgeführt. Sehr große, vollständig aufgeklappte Bäume können weiterhin Darstellungsaufwand verursachen.
* Die vorhandene Abhängigkeit `PySide6>=6.6` (vollständiges Paket einschließlich Qt WebEngine, nicht nur PySide6-Essentials) genügt; keine zusätzliche Bibliothek für LETZ_BOOKMARK. Die übrigen Werkzeuge und ihre Berechnungen bleiben unverändert.

## Historische Änderungen in 1.8.0

* LF_SHORTPROMPTS 1.2.0 aus dem gelieferten Archiv als siebte native Werkzeugseite eingebunden. Startkachel, Titel, MENÜ-Rückkehr und Fenster-Schließen verwenden die vorhandene Navigation.
* 54 Kategorien und 847 Kurzprompts aus `LF_SHORTPROMPTS/prompt_generator_defaults.json` unverändert übernommen (Datei bytegleich zur Lieferung). Die native Seite verwendet ausschließlich diese Datei; die älteren, bereits in der Ausgangsversion enthaltenen und nicht eingebundenen Prompt-Generator-Module und deren Daten bleiben unverändert als Altbestand erhalten.
* Direkte Suche über Kategorie, Prompt und Beschreibung, öffnungsfähige Kategorien, Alle öffnen/schließen, Löschen mit Bestätigung, Hinzufügen zu bestehenden/neuen Kategorien und mehrzeiliger Promptgenerator mit Kopierfunktionen.
* Native Darstellung mit vorhandenen MetalButtons, Plates, Farben, Schriften und Fensterrahmen. Statt hunderter einzelner Karten-Widgets nutzt die Integration einen Qt-Baum mit einheitlichen Zeilenhöhen und eine gemeinsame Detailansicht; die Schaltflächen beziehen sich auf die aktuelle Auswahl. Kein zusätzlicher HTTP-Server, kein Browser, keine neue Bibliothek für die native Seite.
* Ursprüngliches HTML/CSS/JS/Server-Projekt in `LF_SHORTPROMPTS/` weiterhin separat startbar; fehlendes Favicon aus dem gelieferten Terminal-Symbol ergänzt. Beide Oberflächen verwenden dieselbe JSON-Datei. Nicht gleichzeitig in beiden Oberflächen schreiben; die Schreibsperre des Servers wirkt nur innerhalb desselben Prozesses.
* Keine Suchindizes, Berechnungs-/Ergebnis-Caches oder Datenbanken neu eingeführt. Die bestehende Rechenlogik der übrigen Werkzeuge wurde nicht verändert. Keine Testdateien im Release.

## Historische Änderungen in 1.7.3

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
| **LF_SHORTPROMPTS** | 847 Kurzprompts in 54 Kategorien suchen, kopieren, hinzufügen, löschen und zu eigenen Prompts kombinieren. |
| **LETZ_BOOKMARK** | Browser-Lesezeichen als HTML importieren, Ordner und Links organisieren, exakte URL-Duplikate markieren und als HTML exportieren. |
| **LETZ MP4 CONVERTER** | MP4 zu MP3 konvertieren und MP3 exakt schneiden. |
| **LETZ BEDJ – BETA_V0.7.1** | Zwei MP3-/MP4-Decks, Medienbibliothek, Playlist, Crossfade und Video-Player. |

* Ordner ansteuern und **einzelne Bilder** oder den **ganzen Ordner** übernehmen.
* **Thumbnails** aller gewählten Bilder; Klick auf ein Bild wählt es ab bzw. wieder an, **ALLE AN / AUS** schaltet alle um.
* **LETZ_FETZ** startet die Bearbeitung.
* Ergebnisse landen im neuen Unterordner **`LETZ_FETZ_DONE`** des gewählten Ordners. Ausgangsbilder werden **nie gelöscht und nie überschrieben**.
* **Fortschrittsanzeige** mit Prozent, Anzahl, verstrichener Zeit und **Restzeit**.
* Abschlussmeldung **LETZ_FETZ_DONE** mit Button **ARCHIV**, der den Ordner `LETZ_FETZ_DONE` öffnet.
* Automatische Erkennung aller Threads, Bearbeitung mit **Threads − 1** parallelen Workern.

## Installation

Voraussetzung: **Python 3.10 oder neuer** (Windows, macOS, Linux). Das mitgelieferte TerminTool benötigt außerdem **tkinter** (standardmäßig in Windows-Python enthalten); die integrierte Bedienoberfläche verwendet PySide6 einschließlich Qt WebEngine für LETZ_BOOKMARK, LETZ MP4 CONVERTER und LETZ BEDJ. Beide Audiowerkzeuge benötigen zusätzlich FFmpeg, FFprobe und FFplay (lokal über den Werkzeugdialog importieren; die Programme sind nicht im Archiv enthalten). Für die native BEDJ-Wiedergabe ist zusätzlich eine passende libmpv-Bibliothek (Client API 2) erforderlich; siehe Installationshinweis oben.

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

1. **Menüpunkt wählen** – zehn Start-Buttons in drei zentrierten Reihen (4 + 3 + 3; 100 × 100 px Symbolfläche + Beschriftung). Für Termine **TERMIN-TOOL**, für Rechnungen **CALCULATOR**, für Tabellen **TABLEVIEWER**, für Kurzprompts **LF_SHORTPROMPTS**, für Lesezeichen **LETZ_BOOKMARK** und für Audio **LETZ MP4 CONVERTER** bzw. **LETZ BEDJ – BETA_V0.7.1** verwenden; für Bilder die ersten drei.
2. **Einstellungen** – je nach Menüpunkt *KOMPRESSION* (20 %, 50 %, 80 %) und/oder *ZIELFORMAT* (PNG, WEBP, JPEG, JPG, ICO).
3. **ORDNER / BILDER WÄHLEN** – im Auswahlfenster zum Ordner navigieren (Ordnerbaum, Pfadfeld, HOCH, START, BILDER, DESKTOP).
   * **AUSWAHL ÜBERNEHMEN**: markierte Bilder (Strg/Umschalt für Mehrfachauswahl, Doppelklick übernimmt ein Bild).
   * **GANZEN ORDNER ÜBERNEHMEN**: alle unterstützten Bilder des Ordners.
4. **Thumbnails prüfen** – Klick auf eine Kachel wählt das Bild ab (abgedunkelt, „ABGEWÄHLT“) oder wieder an.
5. **LETZ_FETZ** – Bearbeitung startet; Fortschritt und Restzeit laufen unten mit. Eingaben sind währenddessen gesperrt.
6. **LETZ_FETZ_DONE** – Zusammenfassung; **ARCHIV** öffnet den Ergebnisordner (auch später über den ARCHIV-Button der Werkstatt).

## LF_SHORTPROMPTS (siebter Startbutton)

* **MENÜ** und **SCHLIESSEN** führen zurück zur Startansicht. Die Seite wird erst beim ersten Aufruf erzeugt. Der Promptgenerator-Entwurf bleibt während der laufenden LETZ_FETZ-Sitzung beim Menüwechsel erhalten, wird jedoch nicht gespeichert.
* **SUCHE** berücksichtigt beliebig kombinierte Wörter in Kategorienamen, Kurzprompt und Beschreibung, ohne Groß-/Kleinschreibung. Kleine Suchergebnismengen öffnen sich automatisch, größere bleiben kompakt. **LEEREN**, **ALLE ÖFFNEN** und **ALLE SCHLIESSEN** aktualisieren die Ansicht und den Buttonzustand.
* Eine Kategorie über den Pfeil öffnen. Kurzprompt auswählen: rechts erscheinen der vollständige Befehl und die Beschreibung. **KOPIEREN** kopiert nur den Befehl, **LÖSCHEN** entfernt ihn nach Bestätigung. **KATEGORIE LÖSCHEN** entfernt die gesamte Kategorie einschließlich aller Einträge, auch bei aktiver Suche.
* **PROMPT HINZUFÜGEN** öffnet die Auswahl bestehender oder einer neuen Kategorie. Einzeiliger Kurzprompt mit `/` (max. 300 Zeichen), Kategoriename (max. 200 Zeichen), Beschreibung (max. 10.000 Zeichen); Duplikate werden ohne Änderung der Datei abgewiesen. Speichern erfolgt sofort und atomar. Die ursprünglichen Einträge bleiben unabhängig von den Regeln für neue Prompts unverändert erhalten.
* **PROMPTGENERATOR** erlaubt freie Texteingabe und Kombination kopierter Kurzprompts; **VOLLSTÄNDIGEN PROMPT KOPIEREN** übernimmt den gesamten Editorinhalt einschließlich Zeilenumbrüchen. Kein automatischer Versand an eine KI.
* JSON-Datei muss beschreibbar sein. Bei Lesefehlern wird die Verzeichnisverwaltung gesperrt; bei Schreibfehlern bleibt die bisherige Datei erhalten. Original-HTML-Anwendung separat über `LF_SHORTPROMPTS/START_LF_SHORTPROMPTS.bat` oder `python -B LF_SHORTPROMPTS/server.py --open-browser` startbar. Kein gleichzeitiges Bearbeiten in beiden Prozessen.

## LETZ_BOOKMARK (achter Startbutton)

* **DATEIEN HOCHLADEN** importiert eine oder mehrere Browser-Bookmark-HTML-Dateien mit Ordnern, Unterordnern, Beschreibung und unterstützten Metadaten. Links bleiben unveränderbar und werden nicht automatisch geöffnet.
* Auf-/zuklappbare Datei- und Ordnerabschnitte; **ALLE ÜBERNEHMEN** kopiert alle Quellen auf die Hauptebene. Einzelne Dateien, Ordner oder Lesezeichen lassen sich über **ÜBERNEHMEN** in den ausgewählten Zielordner kopieren. Drag-and-drop kopiert von links nach rechts und verschiebt innerhalb der Zielstruktur; Einfügepositionen und Zyklenschutz bleiben erhalten.
* **NEUER ORDNER**, **UNTERORDNER**, **HAUPTEBENE WÄHLEN**, **NAME**, **VERSCHIEBEN**, **LÖSCHEN** und Kontextmenü; Strg+Y benennt den ausgewählten Ordner um. Löschungen werden bestätigt. Identische URLs werden rot markiert und auch in zugeklappten Ordnern gezählt; keine automatische Löschung.
* **HTML EXPORTIEREN** öffnet den Qt-Speicherdialog für die browserkompatible Datei `LETZ_Bookmarks.html`. In Chrome, Edge oder Firefox über den jeweiligen Lesezeichenmanager importieren. Der Zielbrowser entscheidet über Standardordner und Bookmarklets.
* **MENÜ** und **SCHLIESSEN** führen zurück zur Startansicht. Die Daten bleiben bis zum Beenden/Neustart der laufenden Anwendung im Arbeitsspeicher; unexportierte Änderungen gehen beim Beenden verloren. Keine automatische Speicherung. Originalprogramm separat via `LETZ_BOOKMARK/Start_BOOKMARK.bat` oder `python LETZ_BOOKMARK/main.py` startbar.
* Backend bindet ausschließlich an `127.0.0.1`; Host-/Origin-Prüfung, CSP, keine HTTP-Caches, kein dauerhafter Suchindex und keine Datenbank. Originaldateien werden nicht geändert. Grenze: 128 MiB je Importdatei/Exportanfrage; extrem tiefe Verschachtelung unterliegt den Browser- und JSON-Laufzeitgrenzen.

## LETZ MP4 CONVERTER (neunter Startbutton)

* **MP4_TO_MP3:** FFmpeg-bin-Ordner mit FFmpeg, FFprobe und FFplay wählen; eine MP4, mehrere MP4 oder einen Ordner einschließlich Unterordnern auswählen. Parallelität automatisch: verfügbare logische Threads minus 1, mindestens 1. Ausgabe als MP3 (libmp3lame VBR Q0) mit Titel, Metadaten und Cover bzw. Platzhalter im gemeinsamen Ordner `LETZ_MP3_KONVERTIERT`. Eingangs-/Ausgabelisten können geleert werden, ohne Dateien zu löschen.
* **MP3_TRIMMER:** MP3 wählen, Wellenform und Schnittmarkierungen verwenden, Start/Ende in Sekunden eingeben oder direkt ziehen, vollständigen Titel bzw. markierten Bereich abspielen, Stopp, Schnitt exportieren. Ausgabe im Ordner `TRIMMED`; Sample-genaue Bereichsberechnung, mindestens 50 ms (bei kürzeren Quellen gesamte Datei), vorhandene Tags soweit vom Originalverfahren unterstützt. Quelldateien bleiben unverändert.
* Bei fehlender MP3-Codec-Unterstützung des eingebetteten Browsers wird die vollständige Vorschau als WAV gestreamt. Dieser Fallback ist nicht beliebig seekbar und unterliegt der WAV-Größengrenze (4 GiB). Die normale MP3-Wiedergabe bleibt unverändert. Beim Verlassen des Tools wird die Wiedergabe beendet; Konvertierungen und Exporte laufen weiter.
* Die ursprüngliche Anwendung ist separat über `LETZ_MP4_CONVERTER/START_LETZ.bat` bzw. `python -B main.py` aus diesem Unterordner startbar. Die dortige README enthält die Details des Originalverfahrens.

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
│       ├── shortprompts_page.py  native LF_SHORTPROMPTS-Oberfläche
│       ├── bookmark_page.py  eingebettete LETZ_BOOKMARK-Oberfläche und Exportdialog
│       ├── mp4_page.py     eingebetteter Converter, native Dateiauswahl und Sitzungssteuerung
│       └── main_window.py  Startseite mit 9 Buttons, Werkstatt, AUFLÖSUNG, SCHLIESSEN-Verhalten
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
├── TABLEVIEWER/           vollständige ursprüngliche HTML-/JS-Tabellenquellen
│   ├── Rechner.html
│   ├── css/  js/  assets/
│   └── README.md
├── LF_SHORTPROMPTS/      ursprüngliche HTML-Anwendung und gemeinsame Dateilogik
│   ├── directory.py      direkte Suche, Validierung und atomare Änderungen
│   ├── server.py         ursprünglicher HTTP-Server und Fachlogik
│   ├── prompt_generator_defaults.json  847 Kurzprompts / 54 Kategorien
│   ├── index.html, assets/
│   ├── START_LF_SHORTPROMPTS.bat
│   └── README.md
├── LETZ_BOOKMARK/        vollständiger Bookmarkmanager
│   ├── backend/          Import, Export, HTTP-Server, Sitzung
│   ├── frontend/         HTML, CSS, JS, Original-Logo
│   ├── main.py, Start_BOOKMARK.bat
│   └── README.md
├── LETZ_MP4_CONVERTER/   vollständiger MP4-/MP3-Converter und Trimmer
└── LETZ_BEDJ/            vollständiges DJ-Werkzeug BETA_V0.7.1 mit Standalone-Start
    ├── app/              Controller, FFmpeg-Medienlogik, Trimmer, HTTP-Server
    ├── web/              HTML, CSS, JavaScript beider Funktionsbereiche
    ├── assets/, tools/   Originalbilder, FFmpeg-Importziel
    ├── session.py        eingebettete Server-/Controller-Sitzung
    ├── main.py, START_LETZ.bat, requirements.txt
    └── README.md
```

## Restzeit-Berechnung

Gewichtet wird mit der Pixelanzahl (Rechenaufwand ∝ Pixel), nicht mit der Bildanzahl:
Durchsatz `r = fertige Pixel / verstrichene Zeit`, Restzeit `= offene Pixel / r`. Zwischen zwei Meldungen läuft die Anzeige live herunter.

## Tests

**Prüfstatus Version 1.10.0:** 21 Dateien des Converter-Archivs vollständig entpackt und CRC-geprüft; vier vorhandene Bytecode-Dateien nicht ausgeliefert. Reale Linux-FFmpeg-Prüfungen: Import aller drei Werkzeuge, erneute asynchrone Validierung, Einzeldatei, rekursiver Ordner mit vier Dateien, Duplikatvermeidung, parallele Konvertierungen, Unicode-Dateipfad, Titel und APIC-Cover (Original und Ersatz), unveränderte Originaldateien, Schnitt 0,5–2,0 s mit exakt 66.150 dekodierten Samples bei 44,1 kHz, WAV-Vorschau mit korrekter Länge. HTTP: Ressourcen, Aktionen, Status, Wellenform, Cover, Bytebereich, Vorschau, Export, vier Ablehnungsfälle und Serverbeendigung erfolgreich. 90 s Stereo-Wellenform: je drei Durchläufe, Median alter Python-Pfad 340,8 ms, NumPy-Pfad 164,1 ms, identische Extremwerte und Sample-Zahlen. Chromium-In-Memory-Frontend mit simulierten API-Antworten: Buttons für Auswahl, Parallelität, Start und Leeren, Trimmer-Navigation, Schnittmarken und Export-Payload, Größen 600/800/950/1240 px ohne horizontalen Überlauf im Trimmer, Pause/Fortsetzung der Statusabfragen und keine JS-Laufzeitfehler. Keine tatsächliche native Qt-/Windows-/Audiowiedergabe- oder visuelle End-to-End-Prüfung: PySide6 fehlt; direkte Chromium-HTTP-Navigation ist durch Administratorrichtlinie blockiert. Bestehende externe Regressionstests (ohne Speicherung im Release): 29 bestanden, 14 mangels PySide6 übersprungen, drei Abweichungen bereits in unveränderter 1.9.0 reproduziert (Alt-Prompt-Erwartung 52 statt 54 Kategorien, fehlende Alt-Favicons, Test erwartet die auf Nutzerwunsch ausgelassene Datei `test_termin_tool.py`). Vollständige Engpassfreiheit nicht nachgewiesen. Keine Testdateien im Release.

**Historischer Prüfstatus Version 1.9.0:** LETZ_BOOKMARK: 25 gelieferte Dateien entpackt und CRC-geprüft. Python- und JavaScript-Syntax aller Quellen, acht eindeutige Startmodi statisch geprüft. Import/Export-Rundlauf inkl. Unicode, UTF-16, leeren Ordnern, Metadaten, Sonderzeichen, Trennlinien und URL-Entities; Fehlerfälle; 40 parallele HTTP-Importe, Frontend-Ressourcen, HTTP-Export, acht HTTP-Ablehnungsfälle und Serverbeendigung erfolgreich geprüft. Baumoperationen in Node.js (Kopie, Auswahl, Umordnung, Zyklenschutz, Löschen, Duplikate) erfolgreich geprüft. Synthetischer Lauf mit 25.000 Lesezeichen: Python-Import ca. 0,233 s, Export ca. 0,041 s; JS-Duplikatberechnung ca. 6,77 ms (Einzelmessungen ohne Darstellung). Bestehende externe Regressionstests: 30 bestanden, 14 mangels PySide6 übersprungen, zwei bereits in 1.8.0 bekannte Fehler (veraltete Alt-Prompt-Erwartung und fehlende Alt-Favicons) unverändert. Keine tatsächliche Qt-/WebEngine-Sicht- oder Bedienprüfung, kein nativer Windows-Start, kein echter Drag-and-drop-/Speicherdialog-End-to-End-Test; PySide6 fehlt, Chromium-Lokalnavigation ist durch Administratorrichtlinie blockiert. Vollständige Engpassfreiheit nicht nachgewiesen. Keine Testdateien im Release.

**Prüfstatus Version 1.8.0:** Beide RAR-Archive vollständig entpackt und CRC-geprüft. 857 direkte Suchanfragen mit unabhängiger Referenz abgeglichen; alle erfolgreich. Hinzufügen in vorhandene und neue Kategorie, Löschen einzelner Prompts und vollständiger Kategorien, erneutes Lesen, Duplikat- und Eingabevalidierung, simuliertes atomar fehlgeschlagenes Ersetzen sowie HTTP-Ressourcen, Schreibzugriff und Origin-Schutz erfolgreich geprüft. Die gelieferten 847 Prompts/54 Kategorien blieben bytegleich. Python- und JavaScript-Syntax geprüft. Lokale Median-Suchzeit (100 Wiederholungen pro Anfrage) ca. 0,007 ms leer und 0,67–0,73 ms für drei nichtleere Beispielanfragen, ohne Qt-Darstellung; keine allgemeine Laufzeitgarantie. Native Qt-Laufzeit und Windows-BAT nicht ausführbar (PySide6 nicht verfügbar; Installation in Testumgebung nicht möglich). Direkter Chromium-Aufruf des lokalen Servers durch Administratorrichtlinie blockiert; HTTP-Tests über Python erfolgreich. Keine vollständige visuelle/interaktive Qt-Abnahme und kein projektweiter Performance-Nachweis.

Bestehende Projekttests: 46 ausgeführt, 30 bestanden, 14 übersprungen (fehlendes Qt), 2 bereits im Ausgangsarchiv belegte Fehler: veraltete Erwartung von 52 statt 54 Kategorien im nicht eingebundenen alten Prompt-Generator; fehlende `favicon.ico`-Dateien in CALCULATOR/TABLEVIEWER. Diese nicht beauftragten Altbestandteile wurden nicht verändert. TerminTool: 12 bestanden, 2 Tk-Tests mangels Display übersprungen. Testdateien aus den Ausgangsarchiven nach den Prüfungen nicht mit ausgeliefert; temporäre Testdaten entfernt.

Technische Recherche: [Qt QStackedWidget](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QStackedWidget.html), [Qt QTreeWidget](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QTreeWidget.html), [Qt QTreeView](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QTreeView.html) und [Qt QPlainTextEdit](https://doc.qt.io/qtforpython-6/PySide6/QtWidgets/QPlainTextEdit.html).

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
| 1.12.1 | BEDJ: libmpv-Ausrichtungskorrektur für korrekt stehende Videos in allen nativen Ausgaben |
| 1.12.0 | BEDJ: native libmpv-Wiedergabe, GPU-Ausgabe, Entfernung der HTML-Medienstreams und festen Auflösungs-/FPS-Grenzen |
| 1.11.2 | BEDJ: fortlaufende VP8/Opus-Streams ohne vollständige Vorabkonvertierung, direkte Positionssprünge und Abbruchschutz |
| 1.11.1 | BEDJ: automatische MP4-Codec-Kompatibilität mit temporärer WebM-Wiedergabequelle (ersetzt) |
| 1.11.0 | LETZ BEDJ BETA_V0.7.1, zehn Startkacheln, projektweiter Performance-Audit und einheitliches Workerbudget |
| 1.10.0 | LETZ MP4 CONVERTER als neunte Werkzeugseite, MP4→MP3 und MP3-Trimmer, 3 × 3 Startübersicht und optimierte Wellenformberechnung |
| 1.9.0 | LETZ_BOOKMARK als achte Werkzeugseite im LETZ_FETZ-Fenster, lokale HTML-/Python-Integration, direkter Baum und Export |
| 1.8.0 | LF_SHORTPROMPTS als siebte native Werkzeugseite; vollständige Original-HTML-Anwendung, gemeinsamer Datenbestand, direkte Suche und Verwaltung |
| 1.7.3 | ICO in beiden Konvertierungsmodi, Desktop-Speicherort, Entfernung des Prompt-Generators, sechs Startbuttons, keine Testdateien |
| 1.7.2 | Keine Kodierungs-/Messwertsammlung, Release ohne Testdateien |
| 1.6.0 | Schnellstart durch bedarfsgerecht erzeugte Werkzeugseiten und verzögerte Bildbibliotheksimporte; schnellere unveränderte Formatübernahme und reine JPEG-Konvertierung; JPEG-Fallback bei libjpeg-Pufferfehler; gleichmäßige Thread-Verteilung und vermiedene OpenCV-Überbuchung |
| 1.3.0 | MASSEFFECTCALC → CALCULATOR und MASSEFFECTTABLEVIEW → TABLEVIEWER umbenannt (Oberfläche, Ordner, HTML-Projekte, Doku); TABLEVIEWER zeigt lange Werte vollständig und mehrzeilig ohne Scrollbalken (Qt und HTML); Button AUFLÖSUNG mit gespeicherter, projektweiter Skalierung und Neustart; SCHLIESSEN in einem Tool kehrt zur Hauptansicht zurück; Zeilenhöhen-Berechnung ohne Blockade der Oberfläche; Tests ergänzt |
| 1.2.0 | MASSEFFECTCALC und MASSEFFECTTABLEVIEW als fünfte und sechste native PySide6-Seite im LETZ_FETZ-Design integriert; originale HTML-/JS-Quellen beigelegt; Streaming-Einlesen, paginiertes Tabellenmodell, exakte Rechenschritte und Tests ergänzt |
| 1.1.0 | TerminTool als vierter Startbutton mit Qt-/Metalldesign integriert (sämtliche Eingaben, Auswahl- und Speichermöglichkeiten), ursprüngliches TerminTool erhalten, Windows-BAT ergänzt, Warteschlangen von Thumbnails und Bildverarbeitung begrenzt, Tests und Dokumentation ergänzt |
| 1.0.0 | Erstversion: Bildkomprimierung (20/50/80 % mit Qualitätsschutz), Bildkonverter (PNG/WEBP/JPEG/JPG), Kombi-Modus, Ordner-/Bildauswahl, Thumbnails mit Abwahl, LETZ_FETZ, Fortschritt mit Restzeit, LETZ_FETZ_DONE + ARCHIV, Threads − 1 parallel, Design-Regeln im Regelkatalog |
