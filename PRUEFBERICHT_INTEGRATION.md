# LETZ_FETZ – Prüfbericht Integration 1.1.0

Stand: 12. Oktober 2026

## Umsetzung

- Letzte bereitgestellte Ausgangsversion: LETZ_FETZ 1.0.0; TerminTool_aktualisiert als Terminquelle.
- Alle drei ursprünglichen Bildmodi erhalten. Vierter Startbutton „TERMIN-TOOL“ ergänzt.
- Termine werden innerhalb der vorhandenen PySide6-Oberfläche dargestellt und über den vorhandenen MENÜ-Ablauf verlassen. MetalButtons und originale Farben/Formen werden wiederverwendet.
- Ursprüngliches TerminTool samt Tests und Ausgangsdatei unverändert im Unterordner `TerminTool/` übernommen (zusätzlich `__init__.py` zur Integration). Die fachlichen Routinen zur Prüfung, Serialisierung, Speicherung und zum Laden werden von der neuen Qt-Oberfläche direkt wiederverwendet.
- Kalender, Uhrzeitauswahl, bis zu 5 Erinnerungen, frei editierbare Eingaben, bis zu 100 Termine, Hinzufügen/Bearbeiten/Löschen, Bestätigungsdialoge und atomisches Speichern implementiert.
- Zwei tatsächliche Speicher-/Warteschlangen-Engpässe bei vielen Bildern geändert: ThreadPool-Thumbnailaufträge und ProcessPool-Bildaufträge werden nun begrenzt vorgemerkt (je max. zweimal Worker-Zahl). Bildmathematik und Kompressionsparameter unverändert.
- `LETZ_FETZ_STARTEN.bat` für Windows-Start mit Python-/Abhängigkeitsprüfung erstellt.
- README.md und Projektversion auf 1.1.0 aktualisiert.

## Testergebnisse

| Testbereich | Ergebnis |
|---|---|
| Vorhandene Bild-Engine / Qualität / Dateiabläufe / paralleler Stapel | 18/18 erfolgreich |
| Integration ohne GUI / Termin-Dateiformat / begrenzte Auftragsliste | 3/3 erfolgreich |
| TerminTool-Fachtests | 12/12 erfolgreich |
| Neue Qt-Integrationstests (Button-Navigation, Aktionen, Auswahldialoge) | 3 nicht ausführbar (PySide6 fehlt in Testumgebung) |
| Ursprüngliche Tkinter-GUI-Tests | 2 nicht ausführbar (kein grafischer Displayserver) |
| Python-Syntax der Python-Dateien | erfolgreich |
| Windows-BAT | Inhalt geprüft; Windows-Ausführung hier nicht möglich |

**Einschränkung:** Eine vollständige visuelle Abnahme bzw. realer Windows-Start konnte nicht durchgeführt werden. Für die abschließende Produktivfreigabe ist der GUI-Durchlauf auf einem Windows-System mit Python/PySide6 notwendig. Kein Cache, keine Indexdatei und keine Datenbank wurden neu eingeführt.


## Version 1.11.0

LETZ BEDJ BETA_V0.7.1 integriert. Die aktuellen Prüfungen, Vergleichsmessungen, Worker-Grenzen und die nicht ausführbare native Qt-/Windows-Prüfung sind in README.md, Abschnitt 1.11.0 dokumentiert. 46 bestehende Regressionstests: 29 bestanden, 14 übersprungen, drei bekannte Alt-Abweichungen. Keine Testdateien ausgeliefert.


## Version 1.11.1 – MP4-Wiedergabe BEDJ

Siehe Haupt-README. HTTP- und FFmpeg-Tests (H.264/AAC, stummes MP4, parallele Vorbereitung, Seek, Quellintegrität, Abbruch und Freigabe) bestanden. Isolierte Browserprüfung mit realer WebM- und MP3-Dekodierung, fehlender Codec-Unterstützung und nachträglichem Quellenfehler bestanden. Native Qt-/Windows-Prüfung nicht möglich.


## Version 1.11.2 – direkter BEDJ-MP4-Start

Die vollständige vorherige WebM-Konvertierung wurde durch fortlaufende, getrennte VP8/Opus-Streams ersetzt. Reale HTTP-Streaming-Daten, MSE-Dekodierung im isolierten Chromium, parallele Decks, Pause/Weiter, Stop/Neustart, schneller Positionswechsel, MP3, Live-Canvas, 5-GiB-sparse-Dateigröße, Originalintegrität und Prozessfreigabe geprüft. Startmessung normal 0,693 s, sparse 0,725 s, Seek 0,733 s (je einschließlich abgespielter Medienzeit; Details im Haupt-README). Native Qt-/Windows- und Audioausgabeprüfung nicht ausführbar.

## Version 1.12.1 – BEDJ Video-Ausrichtung

- Änderung: libmpv-Renderaufruf für Qt-OpenGL-FBOs um die Y-Achsen-Korrektur der offiziellen Render-API erweitert. Dadurch sollen Videos in den nativen BEDJ-Ausgaben nicht mehr kopfstehend erscheinen.
- Geprüft: Python-Syntax von `LETZ_BEDJ/mpv_native.py`, `letz_fetz/gui/bedj_native.py` und `main.py` erfolgreich.
- Nicht durchführbar: tatsächliche native Qt-/libmpv-Ausführung unter Windows mit realer GPU-Ausgabe. Die Wirksamkeit der Korrektur ist deshalb in dieser Prüfumgebung nicht praktisch verifiziert.

## Version 1.12.0 – native BEDJ-Wiedergabe

- Syntaxprüfung: 64 Python- und 49 JavaScript-Dateien erfolgreich.
- Simulierte libmpv-C-API: Deckzustände, Transport, Positionssprung, Lautstärke, Generationen und Medienwechsel erfolgreich.
- Isoliertes Chromium mit simulierter Qt-WebChannel-Anbindung: Import, zwei Decks, Play/Pause/Stop, Seek, schnelle Medienwechsel, Ende/Neustart und Aufruf beider Player-Schaltflächen erfolgreich; keine HTML-Medienquelle und keine JavaScript-Fehler in den geprüften Abläufen.
- Reale MP3-/MP4-Dateien: Import, Dauer, Waveform, unveränderte Originaldateien und Sperre des HTTP-Medienpfads im integrierten Modus erfolgreich.
- Nicht durchführbar: native Qt-/libmpv-Ausführung, tatsächliche Hardwaredekodierung, native GPU-Videoausgabe einschließlich Crossfade und separater Player, hörbare Audioausgabe und Windows-Benchmarks. PySide6 und libmpv sind in der Prüfumgebung nicht verfügbar. Die externe libmpv-Bibliothek ist nicht mitgeliefert; Installationshinweise siehe README. Keine vollständige Regression oder Garantie für die Beseitigung aller Engpässe.
