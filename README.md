# HINWEIS
- Das Projekt wird derzeit je nach zeitlichen Möglichkeiten laufend erweitert und verbessert und auch laufend erweitert.


# LETZ_FETZ

![Version](https://img.shields.io/badge/Version-1.12.2-orange)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![Qt](https://img.shields.io/badge/GUI-Qt%206-41CD52)
![Tools](https://img.shields.io/badge/Werkzeugbereiche-10-orange)
![Processing](https://img.shields.io/badge/Verarbeitung-Lokal-blue)
![Architecture](https://img.shields.io/badge/Architektur-Modular-lightgrey)
![FFmpeg](https://img.shields.io/badge/Multimedia-FFmpeg-green)
![libmpv](https://img.shields.io/badge/Playback-libmpv-purple)
![BEDJ](https://img.shields.io/badge/LETZ%20BEDJ-BETA__V0.7.1-orange)

---

## Inhaltsverzeichnis

- [Projektbeschreibung](#projektbeschreibung)
- [Projektinformationen](#projektinformationen)
- [Funktionsübersicht](#funktionsübersicht)
- [Systemvoraussetzungen](#systemvoraussetzungen)
- [Installation](#installation)
- [Externe Medienbibliotheken](#externe-medienbibliotheken)
- [Programmstart](#programmstart)
- [Benutzeroberfläche](#benutzeroberfläche)
- [Bildkomprimierung](#1-bildkomprimierung)
- [Bildkonverter](#2-bildkonverter)
- [Komprimierung und Konverter](#3-komprimierung-und-konverter)
- [Termin-Tool](#4-termin-tool)
- [Calculator](#5-calculator)
- [Tableviewer](#6-tableviewer)
- [LF_SHORTPROMPTS](#7-lf_shortprompts)
- [LETZ_BOOKMARK](#8-letz_bookmark)
- [LETZ MP4 CONVERTER](#9-letz-mp4-converter)
- [LETZ BEDJ](#10-letz-bedj)
- [Auflösung und Skalierung](#auflösung-und-skalierung)
- [Technische Architektur](#technische-architektur)
- [Performance und Ressourcenverwaltung](#performance-und-ressourcenverwaltung)
- [Dateisicherheit und Datenschutz](#dateisicherheit-und-datenschutz)
- [Datenhaltung und Ausgabeordner](#datenhaltung-und-ausgabeordner)
- [Eigenständige Werkzeugstarts](#eigenständige-werkzeugstarts)
- [Projektstruktur](#projektstruktur)
- [Fehlerbehebung](#fehlerbehebung)
- [Bekannte Einschränkungen](#bekannte-einschränkungen)
- [Versionshistorie](#versionshistorie)
- [Prüfstatus](#prüfstatus)
- [Lizenz und Drittanbieterkomponenten](#lizenz-und-drittanbieterkomponenten)
- [Technische Referenzen](#technische-referenzen)

---

## Projektbeschreibung

**LETZ_FETZ** ist eine modular aufgebaute Desktop-Werkzeugsammlung,
die unterschiedliche Aufgabenbereiche der digitalen Datei-, Bild-,
Text-, Daten- und Medienverarbeitung in einer gemeinsamen
Benutzeroberfläche vereint.

Das Projekt kombiniert native Python-/Qt-6-Anwendungen mit lokal
ausgeführten HTML-, CSS- und JavaScript-Oberflächen sowie spezialisierten
Bibliotheken zur Bildanalyse, Bildverarbeitung, Audiokonvertierung,
Videowiedergabe und mathematischen Berechnung.

Ziel des Projekts ist die Zusammenführung verschiedener spezialisierter
Anwendungen in einer zentralen, lokal ausführbaren Arbeitsumgebung.

Die einzelnen Werkzeuge können unmittelbar über das gemeinsame
Hauptmenü aufgerufen werden. Für mehrere integrierte Anwendungen
stehen zusätzlich eigenständige Startmöglichkeiten zur Verfügung.

LETZ_FETZ verarbeitet Dateien grundsätzlich auf dem lokalen Computer.
Eine Cloud-Infrastruktur, ein Benutzerkonto, eine externe Datenbank
oder ein abonnementbasierter Onlinedienst sind für die implementierten
Werkzeugfunktionen nicht erforderlich.

Besondere Schwerpunkte des Projekts sind:

- Lokale Verarbeitung von Dateien und Medien.
- Schutz der ursprünglichen Quelldateien.
- Qualitätsorientierte Bildkomprimierung.
- Automatisierte Stapelverarbeitung.
- Exakte Ganzzahlberechnungen.
- Übersichtliche Verwaltung großer Tabellen.
- Verwaltung und Kombination von KI-Kurzprompts.
- Organisation browserübergreifender Lesezeichen.
- Hochwertige Audioextraktion aus MP4-Dateien.
- Samplebasierter MP3-Schnitt.
- Native Audio- und Videowiedergabe mit libmpv.
- Automatische Nutzung verfügbarer CPU-Ressourcen.
- Modularer und nachvollziehbarer Programmaufbau.
- Verzicht auf persistente Berechnungs-Caches und Suchindizes.

Die grafische Benutzeroberfläche verwendet ein einheitliches
Schwarz-, Orange- und Metalldesign.

---

## Projektinformationen

| Eigenschaft | Beschreibung |
|---|---|
| Projektname | LETZ_FETZ |
| Hauptversion | 1.12.2 |
| Anwendungstyp | Desktop-Multifunktionssoftware |
| Hauptprogrammiersprache | Python |
| Mindestversion Python | 3.10 |
| Grafische Oberfläche | PySide6 / Qt 6 |
| Eingebettete Weboberflächen | Qt WebEngine |
| Native Webanbindung | Qt WebChannel |
| Webtechnologien | HTML, CSS, JavaScript |
| Bildverarbeitung | Pillow |
| Numerische Verarbeitung | NumPy |
| Bildqualitätsanalyse | OpenCV / NumPy |
| Medienverarbeitung | FFmpeg / FFprobe / FFplay |
| Native Medienwiedergabe | libmpv Client API 2 |
| Metadatenverarbeitung | Mutagen |
| Primäre Zielplattform | Windows |
| Weitere Plattformen | Linux und macOS, abhängig von Bibliotheken und Plattformkompatibilität |
| Integrierte Werkzeugbereiche | 10 |
| Verarbeitung | Lokal |
| Externe Datenbank | Nicht erforderlich |
| Benutzerkonto | Nicht erforderlich |
| Cloud-Anbindung | Nicht implementiert |
| Programmstart | Python oder Windows-BAT |

---

## Funktionsübersicht

| Nr. | Werkzeug | Hauptfunktion |
|---:|---|---|
| 01 | BILDKOMPRIMIERUNG | Qualitätsgeschützte Reduktion der Bilddateigröße |
| 02 | BILDKONVERTER | Umwandlung verschiedener Bildformate |
| 03 | KOMPRIMIERUNG & KONVERTER | Bildkonvertierung und Komprimierung in einem Arbeitsgang |
| 04 | TERMIN-TOOL | Verwaltung und strukturierte Speicherung von Terminen |
| 05 | CALCULATOR | Exakte Ganzzahlberechnungen mit verketteten Rechenschritten |
| 06 | TABLEVIEWER | Anzeige und Suche in CSV- und TXT-Dateien |
| 07 | LF_SHORTPROMPTS | Kurzprompt-Verwaltung und Promptgenerator |
| 08 | LETZ_BOOKMARK | Import, Organisation und Export von Browser-Lesezeichen |
| 09 | LETZ MP4 CONVERTER | MP4-zu-MP3-Konvertierung und MP3-Schnitt |
| 10 | LETZ BEDJ | Dual-Deck-Audio-/Video-Player mit Playlist und Übergängen |

---

## Systemvoraussetzungen

### Grundvoraussetzungen

| Komponente | Voraussetzung |
|---|---|
| Betriebssystem | Windows empfohlen |
| Python | Python 3.10 oder neuer |
| Python-Architektur | 64 Bit empfohlen |
| Paketverwaltung | pip |
| Desktop-Oberfläche | Funktionsfähige grafische Systemumgebung |
| Dateizugriff | Lese- und Schreibberechtigungen |
| Arbeitsspeicher | Abhängig von Dateigröße und Parallelität |
| Speicherplatz | Ausreichend für Originale, Ausgaben und temporäre Arbeitsdateien |
| Internet | Für Downloads und Erstinstallation von Abhängigkeiten |

### Zusätzliche Voraussetzungen

Für die vollständige Nutzung aller Werkzeuge werden außerdem benötigt:

- PySide6 einschließlich Qt WebEngine.
- Tcl/Tk beziehungsweise tkinter für eigenständige Anwendungen
  und gemeinsam verwendete Termin-Module.
- FFmpeg.
- FFprobe.
- FFplay.
- libmpv mit Client API 2.
- Funktionierende Grafiktreiber und OpenGL-Unterstützung
  für die native BEDJ-Videoausgabe.
- Ein aktueller Browser für die eigenständigen Browserwerkzeuge.

Eine feste Mindestanforderung an Prozessorleistung oder Arbeitsspeicher
ist im Projekt nicht definiert.

Die tatsächlichen Anforderungen hängen insbesondere von der Anzahl
parallel verarbeiteter Dateien, der Bildauflösung, der Medienauflösung,
dem Codec und der verfügbaren Hardware ab.

---

## Installation

### 1. Projekt herunterladen

Das vollständige Repository über GitHub herunterladen oder klonen.

Beim Download als Archiv muss dieses vollständig entpackt werden.

Die Verzeichnisstruktur des Projekts darf nicht verändert werden,
da integrierte Werkzeuge auf die vorhandenen relativen Dateipfade
und Ressourcen zugreifen.

Das Projektverzeichnis muss beschreibbar sein.

---

### 2. Python installieren

Python 3.10 oder neuer installieren.

Offizielle Downloadseite:

https://www.python.org/downloads/

Unter Windows sollte eine zur Systemarchitektur passende
64-Bit-Installation verwendet werden.

Bei der Installation sollten folgende Komponenten verfügbar sein:

- Python Interpreter
- Python Launcher
- pip
- Tcl/Tk
- tkinter
- PATH-Eintrag für Python

Bei Verwendung des offiziellen Windows-Installers kann die Option

`Add Python to PATH`

aktiviert werden.

### Python überprüfen

```bash
python --version
```

Alternativ unter Windows:

```bat
py -3 --version
```

### pip überprüfen

```bash
python -m pip --version
```

Falls pip in einer Python-Installation mit ensurepip fehlt:

```bash
python -m ensurepip --upgrade
```

### tkinter überprüfen

```bash
python -m tkinter
```

Bei einer funktionsfähigen Installation sollte sich ein
kleines Tcl/Tk-Testfenster öffnen.

Unter Linux kann tkinter abhängig von der Distribution
ein separat zu installierendes Systempaket sein.

---

### 3. Python-Abhängigkeiten installieren

Ein Terminal im Hauptverzeichnis von LETZ_FETZ öffnen.

Anschließend sämtliche Python-Abhängigkeiten über die
vorhandene `requirements.txt` installieren:

```bash
python -m pip install -r requirements.txt
```

Alternativ unter Windows:

```bat
py -3 -m pip install -r requirements.txt
```

### Inhalt der requirements.txt

```text
PySide6>=6.6
Pillow>=10.4
numpy>=1.26
opencv-python-headless>=4.8
mutagen==1.47.0
```

### Verwendete Python-Bibliotheken

| Bibliothek | Version | Aufgabe |
|---|---|---|
| PySide6 | >= 6.6 | Native Qt-6-Benutzeroberfläche, Fenster, Dialoge und WebEngine |
| Pillow | >= 10.4 | Bilddekodierung, Bildkonvertierung und Bildkodierung |
| NumPy | >= 1.26 | Vektorisierte numerische Verarbeitung und Medienanalysen |
| opencv-python-headless | >= 4.8 | Beschleunigte Bildqualitätsmessung |
| Mutagen | 1.47.0 | Verarbeitung von Audio-Metadaten und eingebetteten Titelbildern |

Qt WebEngine wird über die reguläre PySide6-Installation bereitgestellt.

Eine zusätzliche Node.js-, npm-, Rust-, Java- oder WebAssembly-
Installation ist für den regulären Programmstart nicht erforderlich.

### Optionale Einzelinstallation

Falls einzelne Bibliotheken nachinstalliert werden müssen:

```bash
python -m pip install "PySide6>=6.6"
python -m pip install "Pillow>=10.4"
python -m pip install "numpy>=1.26"
python -m pip install "opencv-python-headless>=4.8"
python -m pip install "mutagen==1.47.0"
```

Die Installation über `requirements.txt` ist vorzuziehen.

### Abhängigkeiten kontrollieren

```bash
python -m pip check
```

```bash
python -c "import PySide6, PIL, numpy, cv2, mutagen; print('Python-Bibliotheken verfügbar')"
```

Qt WebEngine separat überprüfen:

```bash
python -c "from PySide6.QtWebEngineWidgets import QWebEngineView; print('Qt WebEngine verfügbar')"
```

Der erfolgreiche Import bestätigt die Verfügbarkeit der Module,
ersetzt jedoch keinen praktischen GUI- oder Wiedergabetest.

---

## Externe Medienbibliotheken

Für die vollständige Funktionalität der Medienwerkzeuge müssen
zusätzlich externe Programme und Bibliotheken installiert werden.

Diese sind nicht vollständig im Projektarchiv enthalten und
werden durch die Haupt-`requirements.txt` nicht installiert.

### Übersicht

| Komponente | Aufgabe | Benötigt für |
|---|---|---|
| FFmpeg | Dekodierung, Kodierung und Wellenformanalyse | MP4 Converter, MP3 Trimmer, BEDJ |
| FFprobe | Analyse von Mediendateien und Laufzeiten | MP4 Converter, MP3 Trimmer, BEDJ |
| FFplay | Bestandteil der geprüften FFmpeg-Installation | Medienwerkzeuge |
| libmpv | Native Audio- und Videowiedergabe | Integriertes LETZ BEDJ |

---

### FFmpeg installieren

Offizielle Webseite:

https://ffmpeg.org/

Downloadseite:

https://ffmpeg.org/download.html

Für Windows wird ein vollständiger FFmpeg-Build empfohlen,
der sämtliche folgenden Programme enthält:

```text
ffmpeg.exe
ffprobe.exe
ffplay.exe
```

Der FFmpeg-Build muss für die MP3-Erzeugung außerdem
den Encoder `libmp3lame` enthalten.

Das heruntergeladene Archiv vollständig entpacken.

Beispiel einer möglichen Installation:

```text
C:\FFmpeg\
└── bin\
    ├── ffmpeg.exe
    ├── ffprobe.exe
    └── ffplay.exe
```

Der tatsächlich verwendete Installationspfad kann frei gewählt werden.

### FFmpeg überprüfen

Wenn FFmpeg im PATH eingetragen ist:

```bash
ffmpeg -version
ffprobe -version
ffplay -version
```

MP3-Encoder überprüfen:

```bash
ffmpeg -hide_banner -encoders
```

In der Encoderliste muss `libmp3lame` verfügbar sein.

### FFmpeg in LETZ MP4 CONVERTER einrichten

1. LETZ_FETZ starten.
2. LETZ MP4 CONVERTER öffnen.
3. Den Button zur Auswahl des FFmpeg-Ordners betätigen.
4. Den Ordner auswählen, in dem sich alle drei Programme befinden.
5. Die automatische Überprüfung abwarten.

Das Werkzeug übernimmt die benötigten Programme und gegebenenfalls
vorhandene DLL-Dateien in das eigene Werkzeugverzeichnis.

```text
LETZ_MP4_CONVERTER/tools/ffmpeg/
```

Eine bereits erfolgreich importierte Installation wird
beim nächsten Start erneut erkannt.

### FFmpeg in LETZ BEDJ einrichten

1. LETZ BEDJ öffnen.
2. FFmpeg-Ordner auswählen.
3. Den vollständigen bin-Ordner angeben.
4. Die Programme durch LETZ BEDJ überprüfen lassen.

Der ausgewählte Pfad wird gespeichert in:

```text
LETZ_BEDJ/settings.json
```

Die mitgelieferte Konfigurationsdatei kann einen installations-
spezifischen Pfad des ursprünglichen Systems enthalten.

Dieser muss auf anderen Computern gegebenenfalls durch den
tatsächlich vorhandenen FFmpeg-Pfad ersetzt werden.

FFmpeg wird in BEDJ insbesondere für die Wellenformanalyse
verwendet. FFprobe wird bei Bedarf zur Medienanalyse und
Dauerermittlung eingesetzt.

---

### libmpv installieren

Für die native Audio- und Videowiedergabe im integrierten
LETZ BEDJ wird libmpv mit Client API 2 benötigt.

Offizielle Webseite:

https://mpv.io/

Installationsinformationen:

https://mpv.io/installation/

Unter Windows muss eine zur Python-Architektur passende
libmpv-Bibliothek bereitgestellt werden.

Übliche Bibliotheksdatei:

```text
libmpv-2.dll
```

Alternativ wird auch nach `mpv-2.dll` gesucht.

Bei einer 64-Bit-Python-Installation muss eine kompatible
64-Bit-Bibliothek verwendet werden.

Sämtliche erforderlichen Begleitbibliotheken des verwendeten
libmpv-Builds müssen ebenfalls vorhanden sein.

Die Installation eines gewöhnlichen mpv-Players beziehungsweise
das Vorhandensein einer `mpv.exe` allein ist nicht ausreichend.

### Methode A – Auswahl über die Benutzeroberfläche

1. LETZ_FETZ starten.
2. LETZ BEDJ öffnen.
3. LIBMPV auswählen.
4. Zur entpackten Bibliotheksdatei navigieren.
5. Die passende DLL auswählen.

Der erfolgreich ausgewählte Pfad kann gespeichert werden in:

```text
LETZ_BEDJ/libmpv_path.txt
```

### Methode B – Bibliothek im Projektverzeichnis

Die Bibliothek kann alternativ im folgenden Verzeichnis
bereitgestellt werden:

```text
LETZ_BEDJ/
└── libmpv/
    ├── libmpv-2.dll
    └── weitere erforderliche Bibliotheken
```

Das Verzeichnis kann bei Bedarf angelegt werden.

### Methode C – Umgebungsvariable

Unter Windows CMD:

```bat
set "LETZ_LIBMPV=C:\libmpv\libmpv-2.dll"
python -B main.py
```

Unter PowerShell:

```powershell
$env:LETZ_LIBMPV = "C:\libmpv\libmpv-2.dll"
python -B main.py
```

Unter Linux:

```bash
export LETZ_LIBMPV=/usr/lib/libmpv.so.2
python -B main.py
```

Der Pfad muss der tatsächlichen lokalen Installation entsprechen.

Das Projekt berücksichtigt auch plattformspezifische
Bibliotheksnamen wie:

```text
libmpv.so.2
libmpv.so
libmpv.2.dylib
libmpv.dylib
```

### Technische Bedeutung von libmpv

libmpv übernimmt im integrierten BEDJ die native Dekodierung
und Wiedergabe der ursprünglichen Mediendateien.

Dadurch ist die Medienwiedergabe nicht mehr ausschließlich von
der Codec-Unterstützung des eingebetteten Browsers abhängig.

Die HTML-Oberfläche dient weiterhin zur Bedienung und
Darstellung des Steuerungszustands.

---

## Programmstart

### Windows

Nach erfolgreicher Installation der Python-Abhängigkeiten:

```text
LETZ_FETZ_STARTEN.bat
```

Die Datei durch Doppelklick ausführen.

Der Starter:

- Wechselt automatisch in das Projektverzeichnis.
- Überprüft das Vorhandensein der main.py.
- Sucht zuerst nach dem Windows-Python-Launcher.
- Verwendet alternativ python.exe.
- Überprüft Python auf Version 3.10 oder neuer.
- Startet die Hauptanwendung.
- Zeigt bei einem Startfehler einen Installationshinweis an.

Die Haupt-BAT installiert Python und fehlende Python-Pakete
nicht automatisch.

### Start über die Kommandozeile

```bash
python -B main.py
```

Alternativ unter Windows:

```bat
py -3 -B main.py
```

Unter Linux oder macOS, sofern Python entsprechend eingerichtet ist:

```bash
python3 -B main.py
```

Die Option `-B` verhindert die zusätzliche Erstellung
von Python-Bytecode-Dateien bei regulären Python-Importen.

---

## Benutzeroberfläche

LETZ_FETZ verwendet eine einheitliche grafische Desktop-Oberfläche
mit dunklem Hintergrund, metallischen Bedienelementen und
orangefarbenen Hervorhebungen.

Die Hauptansicht enthält zehn Werkzeugbuttons,
angeordnet in drei zentrierten Reihen.

### Hauptfunktionen der Benutzeroberfläche

- Zentrales Werkzeugmenü.
- Einheitliche Navigation.
- Individuelle Werkzeugsymbole.
- Native Dateiauswahldialoge.
- Verzeichnisnavigation.
- Fortschrittsanzeigen.
- Statusmeldungen.
- Bestätigungsdialoge.
- Fehlermeldungen.
- Skalierbare Fenster.
- Auflösungsauswahl.
- Vollbildmodus.
- Minimierungsfunktion.
- Verschiebbare Fenster.
- Größenänderung über Fensterränder.
- Nutzung des System-Zwischenspeichers.

### Fenstersteuerung

| Funktion | Beschreibung |
|---|---|
| MENÜ | Rückkehr zur Werkzeugübersicht |
| AUFLÖSUNG | Auswahl der Darstellungsauflösung |
| MIN | Fenster minimieren |
| VOLLBILD | Vollbildmodus umschalten |
| SCHLIESSEN | Werkzeug verlassen beziehungsweise Anwendung beenden |
| F11 | Vollbildmodus umschalten |
| ESC | Vollbildmodus verlassen |

SCHLIESSEN führt innerhalb einer Werkzeugseite grundsätzlich
zurück zur Hauptansicht.

Auf der Hauptansicht beendet SCHLIESSEN die Anwendung.

Während laufender Bildbearbeitungen sind bestimmte
Navigations- und Bedienfunktionen gesperrt.

---

## 1. Bildkomprimierung

Die Bildkomprimierung reduziert die Dateigröße unterstützter Bilder
unter Berücksichtigung eines definierten Qualitätsschutzes.

Das ursprüngliche Dateiformat und die Bildauflösung bleiben
im regulären Komprimierungsmodus erhalten.

### Kompressionsstufen

| Einstellung | Angestrebte Reduktion | Angestrebte verbleibende Dateigröße |
|---|---:|---:|
| 20 % | 20 % | 80 % des Originals |
| 50 % | 50 % | 50 % des Originals |
| 80 % | 80 % | 20 % des Originals |

Die Prozentangaben beziehen sich auf die Reduktion
der ursprünglichen Dateigröße und nicht auf eine
prozentuale Verringerung der Bildauflösung.

### Unterstützte Eingangsformate

```text
PNG
JPEG
JPG
JPE
JFIF
WEBP
```

### Funktionsumfang

- Auswahl einzelner Bilder.
- Mehrfachauswahl.
- Übernahme eines vollständigen Ordners.
- Automatische Erkennung unterstützter Dateiformate.
- Anzeige von Vorschaubildern.
- Individuelle Aktivierung und Deaktivierung von Bildern.
- Gemeinsame Aktivierung und Deaktivierung aller Bilder.
- Automatische Analyse der Quelldateien.
- Auswahl der Kompressionsstufe.
- Qualitätsabhängige Auswahl der Kodierungsparameter.
- Automatische Stapelverarbeitung.
- Fortschrittsanzeige.
- Anzeige der verstrichenen Bearbeitungszeit.
- Restzeitberechnung.
- Zusammenfassung der Verarbeitungsergebnisse.
- Fehlerbehandlung pro Datei.
- Anzeige der Zielerreichung.
- Zugriff auf den Ergebnisordner über ARCHIV.

### Qualitätsschutz durch SSIM

LETZ_FETZ verwendet die Structural Similarity Index Measure,
kurz SSIM, zur Bewertung der strukturellen Bildähnlichkeit.

Die Bildanalyse berücksichtigt die strukturelle Übereinstimmung
zwischen vorbereiteter Bildreferenz und kodierter Ausgabedatei.

### Parameter

| Parameter | Einstellung |
|---|---|
| SSIM-Zielgrenze | 0,98 |
| Analysefenster | 8 × 8 Pixel |
| Farbmodell der gewichteten Analyse | YCbCr |
| Kanalgewichtung | 6 : 1 : 1 |
| Bildverarbeitung | NumPy und OpenCV |

Die Helligkeitsinformationen erhalten gegenüber den
Farbdifferenzinformationen eine höhere Gewichtung.

Die Qualitätsgrenze dient als Steuerungsparameter
für die Auswahl geeigneter Kodierungsstufen.

Eine SSIM-Bewertung von 0,98 ist keine mathematische Garantie
für vollständige visuelle Identität.

Wenn bei einer notwendigen Formatkonvertierung bereits die
höchste verfügbare Kodierungsstufe unter der Qualitätsgrenze
liegt, verwendet die Engine die bestmögliche verfügbare Stufe.

### Intelligente Kompressionssuche

Die Kompressionsengine erzeugt eine abgestufte Auswahl
unterschiedlicher Kodierungsparameter.

Die Auswahl erfolgt über eine abgesicherte Interpolationssuche
auf Grundlage des Regula-falsi-/Illinois-Verfahrens.

Dabei werden zwei Zielgrößen berücksichtigt:

1. Erreichung der gewünschten Dateigröße.
2. Einhaltung des vorgesehenen Qualitätsschutzes.

Die Qualität hat bei der Auswahl Vorrang vor der
erzwungenen Erreichung einer bestimmten Kompressionsrate.

Wenn im gleichen Format keine kleinere sinnvolle Ausgabedatei
erzielt wird, kann die Originaldatei bytegenau übernommen werden.

### Formatspezifische Verarbeitung

#### JPEG

- Adaptive JPEG-Qualitätsstufen.
- Berücksichtigung vorhandener Quantisierungstabellen.
- Hochwertige Farbabtastung bei hohen Qualitätsstufen.
- Qualitätsabhängige Wahl der Kodierung.
- Qualitätsanalyse vor Auswahl des Ergebnisses.

#### PNG

- Verlustfreie PNG-Komprimierung.
- Unterschiedliche Kompressionsparameter.
- Optionale Palettenreduzierung.
- Palettenstufen mit 256, 128 oder 64 Farben.
- Fehlerdiffusion bei geeigneten Kodierungsstufen.
- Qualitätsabhängige Auswahl der kleineren Dateivariante.

#### WEBP

- Verlustfreie WEBP-Kodierung.
- Verlustbehaftete WEBP-Kodierung.
- Adaptive Qualitätsparameter.
- Berücksichtigung transparenter Bildbereiche.

Animierte Bilder können bei einer formatgleichen
Komprimierung unverändert übernommen werden, damit die
Animation nicht durch eine Einzelbildkodierung verloren geht.

### Ergebnis

Sämtliche Ergebnisse werden in einem separaten
Ausgabeordner gespeichert:

```text
LETZ_FETZ_DONE/
```

Die Quelldateien werden nicht überschrieben.

---

## 2. Bildkonverter

Der Bildkonverter wandelt unterstützte Bilddateien in
andere Bildformate um.

Der Schwerpunkt liegt auf einer möglichst hohen Bildtreue.

### Unterstützte Eingangsformate

| Format | Dateiendungen |
|---|---|
| PNG | .png |
| JPEG | .jpg, .jpeg, .jpe, .jfif |
| WEBP | .webp |
| Bitmap | .bmp |
| TIFF | .tif, .tiff |
| GIF | .gif |

### Unterstützte Ausgabeformate

```text
PNG
WEBP
JPEG
JPG
ICO
```

### Funktionsumfang

- Konvertierung einzelner Dateien.
- Mehrfachkonvertierung.
- Stapelkonvertierung vollständiger Ordner.
- Automatische Formaterkennung.
- Auswahl des Zielformats.
- Verarbeitung transparenter Bilder.
- Übernahme unterstützter Bildmetadaten.
- Verarbeitung eingebetteter Farbprofile.
- Berücksichtigung der EXIF-Bildausrichtung.
- Vermeidung unnötiger Neukodierungen.
- Automatische Benennung der Ausgabedateien.

### Konvertierung nach PNG

Die PNG-Kodierung erfolgt grundsätzlich verlustfrei
bezogen auf die vorbereiteten Bilddaten.

Unterstützte Transparenzinformationen können erhalten bleiben.

### Konvertierung nach WEBP

Verlustfreie Bildquellen können verlustfrei kodiert werden.

Für bereits verlustbehaftete Bildquellen wird eine
hochwertige WEBP-Kodierung mit Qualitätsstufe 95 verwendet.

### Konvertierung nach JPEG und JPG

- JPEG-Qualität 95.
- Volle Farbauflösung mit 4:4:4-Abtastung.
- Transparente Bildbereiche werden auf Weiß dargestellt.
- JPEG besitzt keine eigene Alphakanal-Unterstützung.

### Formatgleiche Konvertierung

Verwenden Quelle und Ziel denselben Codec, kann die Datei
bytegenau übernommen werden.

Beispiel:

```text
bild.jpg → bild.jpeg
```

Dadurch werden unnötige Neukodierungen und zusätzliche
Generationsverluste vermieden.

### Farbmanagement

Soweit technisch unterstützt, berücksichtigt die Konvertierung:

- ICC-Farbprofile.
- EXIF-Metadaten.
- DPI-Informationen.
- EXIF-Bildausrichtung.
- CMYK-Farbkonvertierung.
- Konvertierung nach sRGB.
- Skalierung von 16-Bit-Graustufen auf 8 Bit.

Die verlustfreie Kodierung eines Zielformats bedeutet
nicht zwangsläufig, dass bei jeder Farbmodell- oder
Farbtiefenumwandlung sämtliche Originalinformationen
unverändert erhalten bleiben.

### Windows-Icon-Konverter

LETZ_FETZ kann aus geeigneten PNG-Bilddateien
mehrstufige Windows-Icon-Dateien erstellen.

#### Anforderungen an die Quelldatei

- PNG-Datei.
- Tatsächlich vorhandene Transparenz.
- Mindestens 1024 × 1024 Pixel.
- Beide Bilddimensionen müssen die Mindestgröße erreichen.

#### Enthaltene Icon-Auflösungen

| Größe | Auflösung |
|---|---|
| 1 | 16 × 16 Pixel |
| 2 | 24 × 24 Pixel |
| 3 | 32 × 32 Pixel |
| 4 | 48 × 48 Pixel |
| 5 | 64 × 64 Pixel |
| 6 | 128 × 128 Pixel |
| 7 | 256 × 256 Pixel |

Alle sieben Auflösungen werden in einer gemeinsamen
ICO-Datei gespeichert.

Die Transparenz bleibt erhalten.

Nicht quadratische Bilder werden proportional auf
einer transparenten quadratischen Fläche positioniert.

Die Skalierung erfolgt mittels Lanczos-Verfahren.

Die eingebetteten PNG-Daten werden verlustfrei kodiert.
Die notwendige Größenreduzierung selbst ist nicht pixelverlustfrei.

---

## 3. Komprimierung und Konverter

Dieses Werkzeug kombiniert die Funktionen der
Bildkomprimierung und Bildkonvertierung in einem Arbeitsgang.

### Funktionsumfang

- Auswahl der Quelldateien.
- Festlegung eines Zielformats.
- Auswahl einer Kompressionsstufe.
- Automatische Konvertierung.
- Automatische Kompressionssuche.
- SSIM-basierte Qualitätsbewertung.
- Formatspezifische Optimierung.
- Stapelverarbeitung.
- Fortschrittsanzeige.
- Speicherung in einem separaten Ergebnisordner.

### Unterstützte Einstellungen

```text
Kompression:

20 %
50 %
80 %

Zielformat:

PNG
WEBP
JPEG
JPG
ICO
```

Die angestrebte Dateigröße wird relativ zur ursprünglichen
Quelldatei bestimmt.

Je nach Quellformat, Zielformat und Bildinhalt kann
die gewünschte Reduktion nicht immer erreicht werden.

Bei der ICO-Erstellung haben die vorgeschriebenen sieben
Auflösungen und die Transparenz Vorrang.

Eine ICO-Datei kann deshalb trotz ausgewählter
Kompressionsstufe größer als die Quelldatei werden.

Für ICO wird aufgrund der veränderten Auflösungen
keine reguläre Vollbild-SSIM-Messung durchgeführt.

---

## 4. Termin-Tool

Das TERMIN-TOOL dient zur strukturierten Erstellung,
Bearbeitung und Speicherung persönlicher Termine.

Die integrierte Oberfläche verwendet native Qt-Widgets
und greift auf die fachlichen Routinen des ursprünglichen
TerminTool-Projekts zurück.

### Kapazitäten

| Eigenschaft | Grenze |
|---|---:|
| Maximale Anzahl an Terminen | 100 |
| Erinnerungen pro Termin | 5 |
| Minimale Termindauer | 1 Minute |
| Maximale Termindauer | 10080 Minuten |
| Standarddauer | 5 Minuten |
| Standarderinnerung | 30 Minuten vorher |

### Terminbestandteile

- Optionales Emoji.
- Termintitel.
- Datum.
- Uhrzeit.
- Termindauer.
- Terminbeschreibung.
- Bis zu fünf Erinnerungsangaben.

### Eingabehilfen

- Grafischer Monatskalender.
- Vorheriger Monat.
- Nächster Monat.
- Direkte Auswahl eines Kalendertages.
- HEUTE-Funktion.
- Grafische Uhrzeitauswahl.
- Stunden- und Minutenauswahl.
- Vorgegebene oder frei editierbare Termindauer.
- Erinnerungsdialoge.

### Erinnerungsintervalle

Erinnerungen können über die Eingabehilfen in
folgenden Einheiten festgelegt werden:

```text
Minuten
Stunden
Tage
Wochen
```

Die Auswahldialoge unterstützen Werte von 1 bis 999.

Wenn keine Erinnerung eingetragen wurde, wird automatisch
eine Erinnerung von 30 Minuten vor dem Termin ausgegeben.

### Terminverwaltung

| Funktion | Beschreibung |
|---|---|
| HINZUFÜGEN | Neuen Termin erstellen |
| AKTUALISIEREN | Ausgewählten Termin bearbeiten |
| AUSWAHL LÖSCHEN | Einzelnen Termin entfernen |
| ALLE LÖSCHEN | Gesamte Terminliste entfernen |
| LEEREN | Eingabefelder zurücksetzen |
| SPEICHERN | Vollständige Terminliste auf Datenträger schreiben |
| MENÜ | Zur Hauptansicht zurückkehren |

Löschvorgänge werden über Bestätigungsdialoge abgesichert.

### Dateiformat und Speicherung

Die Termine werden in folgender Datei gespeichert:

```text
Termine.txt
```

Speicherort ist der Desktop des aktuellen Benutzers.

Unter Windows wird der tatsächliche Desktop über die
Systemfunktion SHGetKnownFolderPath ermittelt.

Dadurch werden auch unterstützte Desktop-Umleitungen,
beispielsweise über OneDrive, berücksichtigt.

Auf anderen Plattformen wird verwendet:

```text
~/Desktop/Termine.txt
```

Die Datei wird als UTF-8 mit BOM geschrieben.

Die Speicherung erfolgt atomar über eine temporäre Datei
mit anschließendem Ersetzen der Zieldatei.

Vorhandene Termine werden beim nächsten Programmstart
erneut geladen.

### Kompatibilität

Das ursprüngliche TerminTool bleibt im Projekt enthalten.

Falls noch keine Desktop-Datei vorhanden ist, kann
die mitgelieferte Datei

```text
TerminTool/Termine.txt
```

als Ausgangsquelle gelesen werden.

Ältere Termin-Dateien ohne explizite Termindauer
werden weiterhin unterstützt.

### Wichtiger Hinweis

Das Termin-Tool speichert strukturierte Erinnerungsangaben.

Ein eigenständiger Hintergrunddienst, automatische
Systembenachrichtigungen oder eine Synchronisation
mit externen Kalenderdiensten sind nicht implementiert.

Nicht gespeicherte Änderungen können beim Beenden
oder Neustarten der Anwendung verloren gehen.

---

## 5. CALCULATOR

CALCULATOR ist ein Ganzzahlrechner für exakte Berechnungen
mit sehr großen positiven und negativen Ganzzahlen.

Im Gegensatz zu einem herkömmlichen Gleitkommarechner
arbeitet CALCULATOR mit Ganzzahlarithmetik.

### Unterstützte Rechenoperationen

| Operation | Funktion |
|---|---|
| Addition | Addition zweier Ganzzahlen |
| Subtraktion | Subtraktion zweier Ganzzahlen |
| Multiplikation | Multiplikation zweier Ganzzahlen |
| Division | Ganzzahldivision mit Quotient und Rest |

### Unterstützte Eingaben

- Positive Ganzzahlen.
- Negative Ganzzahlen.
- Beliebig lange Ganzzahlen innerhalb der Systemressourcen.
- Dezimale Ganzzahldarstellung.
- Eingaben mit Leerzeichen.
- Eingaben mit Zeilenumbrüchen.
- Optionales positives oder negatives Vorzeichen.

Leerzeichen und Zeilenumbrüche werden bei der
Zahlenverarbeitung entfernt.

Dezimalbrüche, wissenschaftliche Gleitkommaoperationen
und symbolische Algebra sind nicht Bestandteil
dieses Rechners.

### Großzahlarithmetik

Die native Implementierung verwendet Python-Ganzzahlen
mit dynamischer Präzision.

Eine spezielle rekursive Dezimalkonvertierung ermöglicht
die Verarbeitung von Zahlen oberhalb des standardmäßigen
Python-Limits von 4300 Dezimalziffern.

Die tatsächlich mögliche Zahlengröße wird durch
Arbeitsspeicher, Rechenzeit und Systemressourcen begrenzt.

### Ganzzahldivision

Die Division liefert:

- Exakten ganzzahligen Quotienten.
- Exakten Rest.
- Kontrollausgabe.
- Fehlerbehandlung bei Division durch null.

Der Quotient wird in Richtung null gerundet.

Der Rest erhält das Vorzeichen des Dividenden.

Damit bleibt das Verhalten zur ursprünglichen
JavaScript-BigInt-Implementierung kompatibel.

### Verkettete Rechenschritte

Mehrere Berechnungen können zu einer gemeinsamen
Rechenkette verbunden werden.

Das Ergebnis eines Schrittes wird automatisch als
erster Operand des folgenden Schrittes verwendet.

Bei einer Division wird der Quotient weitergereicht.

Änderungen an vorherigen Eingaben lösen die
Neuberechnung der nachfolgenden Schritte aus.

### Bedienfunktionen

- SCHRITT HINZUFÜGEN.
- ALLES NEU BERECHNEN.
- ALLES LEEREN.
- Einzelnen Schritt entfernen.
- Ergebnis kopieren.
- Automatische Schrittnummerierung.
- Anzeige fehlerhafter Eingaben.
- Automatische Neuberechnung.

### Datenverarbeitung

Es wird keine Datenbank und kein persistenter
Zwischenergebnis-Cache verwendet.

Die aktuelle Rechenkette befindet sich während der
Programmausführung im Arbeitsspeicher.

### Eigenständige Browserfassung

Die ursprüngliche HTML-Version ist weiterhin enthalten:

```text
CALCULATOR/Rechner.html
```

Diese verwendet JavaScript BigInt.

Eine zusätzliche WebAssembly-Installation
ist nicht erforderlich.

---

## 6. TABLEVIEWER

TABLEVIEWER dient zur lokalen Analyse und übersichtlichen
Darstellung strukturierter Text- und Tabellendateien.

### Unterstützte Dateiformate

```text
CSV
TXT
```

Die ausgewählten Quelldateien werden ausschließlich gelesen.

### Unterstützte Zeichenkodierungen

- UTF-8.
- UTF-8 mit BOM.
- Windows-1252 als Fallback.

### Automatische Trennzeichenerkennung

| Trennzeichen | Unterstützung |
|---|---|
| Komma | Ja |
| Semikolon | Ja |
| Pipe | Ja |
| Tabulator | Ja |
| Einzelne Leerzeichen | Ja |
| Mehrere Leerzeichen | Ja |

Bei Komma- und Semikolon-CSV werden CSV-Anführungszeichen
und mehrzeilige Felder über den CSV-Parser berücksichtigt.

### Tabellenimport

- Automatische Erkennung des Trennzeichens.
- Übernahme der Spaltenüberschriften.
- Heuristische Erkennung mehrzeiliger Überschriften.
- Zusammenführung von bis zu drei Überschriftenzeilen.
- Überspringen erkannter wiederholter Überschriften.
- Ergänzen fehlender Spaltenwerte.
- Begrenzung überzähliger Spaltenwerte
  auf die erkannte Tabellenbreite.
- Hintergrundimport in der nativen Oberfläche.

Die automatische Interpretation der Tabellenstruktur
erfolgt heuristisch.

### Tabellenansicht

- Dynamisch aufgeteilte Spalten.
- Ein- und Ausblenden einzelner Spalten.
- Mehrzeilige Darstellung langer Werte.
- Automatischer Textumbruch.
- Dynamische Zeilenhöhe.
- Berücksichtigung vorhandener Zeilenumbrüche.
- Anzeige von Tabelleninformationen.
- Anzeige der aktuellen Seite.
- Anzeige des aktuellen Datensatzbereichs.

### Datensätze pro Seite

```text
25
50
100
250
500
```

### Seitennavigation

| Funktion | Beschreibung |
|---|---|
| ERSTE SEITE | Anfang der Tabelle |
| VORHERIGE | Vorherige Seite |
| NÄCHSTE | Nächste Seite |
| LETZTE SEITE | Ende der Tabelle |
| ZUFÄLLIGE SEITE | Zufällig ausgewählte Seite |
| GEHE | Direkter Sprung zur eingegebenen Seitennummer |
| SEITENANFANG | Anfang der aktuellen Tabellenansicht |
| SEITENENDE | Ende der aktuellen Tabellenansicht |

### Suchfunktion

Die Suche berücksichtigt die gesamte geladene Tabelle
und ist nicht auf die aktuell angezeigte Seite beschränkt.

Die Groß- und Kleinschreibung wird bei der Suche ignoriert.

Der erste passende Datensatz wird in einem Trefferdialog
mit seinen Spaltenwerten dargestellt.

Über ZUM DATENSATZ kann unmittelbar zur zugehörigen
Tabellenseite und Tabellenzeile gewechselt werden.

Bei fehlender Übereinstimmung wird eine entsprechende
Meldung ausgegeben.

### Technische Umsetzung

Die native Darstellung verwendet ein Qt-Tabellenmodell.

Dadurch wird nur die jeweils aktuelle Tabellenseite
über das Modell bereitgestellt.

Die geladenen Datensätze verbleiben im Arbeitsspeicher.

Die Suche erfolgt direkt über die geladenen Zeilen.

Es wird kein persistenter Suchindex erzeugt.

### Eigenständige Browserfassung

```text
TABLEVIEWER/Rechner.html
```

---

## 7. LF_SHORTPROMPTS

LF_SHORTPROMPTS ist eine lokale Kurzprompt-Verwaltung
mit integriertem Promptgenerator.

Das Werkzeug unterstützt die Organisation, Suche,
Erstellung und Kombination wiederverwendbarer Textbefehle.

### Mitgelieferter Datenbestand

| Eigenschaft | Anzahl im ausgelieferten Datenbestand |
|---|---:|
| Kategorien | 54 |
| Kurzprompts | 847 |

Die Angaben beziehen sich auf die vom tatsächlich
integrierten LF_SHORTPROMPTS verwendete JSON-Datei.

### Kategorienverwaltung

- Vorhandene Kategorien anzeigen.
- Kategorien öffnen und schließen.
- Alle Kategorien öffnen.
- Alle Kategorien schließen.
- Neue Kategorien erstellen.
- Kategorien einschließlich ihrer Inhalte löschen.
- Bestätigungsdialoge vor Löschvorgängen.

### Kurzprompt-Verwaltung

- Kurzprompts auswählen.
- Vollständigen Kurzprompt anzeigen.
- Zugehörige Beschreibung anzeigen.
- Kurzprompt kopieren.
- Neue Kurzprompts erstellen.
- Vorhandene Kategorien für neue Einträge auswählen.
- Neue Kategorien für Kurzprompts erstellen.
- Kurzprompts löschen.
- Doppelte Einträge erkennen und abweisen.

### Suchfunktion

Die Suchfunktion berücksichtigt:

- Kategorienamen.
- Kurzprompt.
- Beschreibung.
- Kombinationen mehrerer Suchbegriffe.

Die Suche arbeitet unabhängig von der Groß- und
Kleinschreibung.

Kleine Ergebnismengen können automatisch geöffnet werden.

Größere Ergebnismengen werden übersichtlich
in kompakten Kategorien dargestellt.

### Eingaberegeln für neue Einträge

| Eigenschaft | Grenze |
|---|---:|
| Kategoriename | 200 Zeichen |
| Kurzprompt | 300 Zeichen |
| Beschreibung | 10000 Zeichen |

Neue Kurzprompts werden als einzeilige Befehle
mit führendem Schrägstrich erstellt.

Die bereits mitgelieferten ursprünglichen Einträge
bleiben von den Regeln für neue Einträge unberührt.

### Promptgenerator

Der integrierte Promptgenerator ermöglicht die Erstellung
umfangreicher individueller Prompts.

#### Funktionen

- Freie Texteingabe.
- Kombination mehrerer Kurzprompts.
- Ergänzung individueller Anweisungen.
- Erstellung mehrzeiliger Prompts.
- Kopieren des vollständigen Editorinhalts.
- Erhaltung vorhandener Zeilenumbrüche.
- Weiterbearbeitung während derselben Programmsitzung.

Über die Funktion VOLLSTÄNDIGEN PROMPT KOPIEREN
wird der gesamte erstellte Text in die Zwischenablage
übernommen.

Der Promptgenerator versendet keine Inhalte automatisch
an ChatGPT oder andere KI-Dienste.

### Datenhaltung

Die integrierte LF_SHORTPROMPTS-Oberfläche verwendet:

```text
LF_SHORTPROMPTS/prompt_generator_defaults.json
```

Änderungen an Kategorien und Kurzprompts werden sofort
und atomar in dieser JSON-Datei gespeichert.

Die Datei muss beschreibbar sein.

Bei einem Schreibfehler bleibt die bisherige Datei erhalten.

Bei einem Lesefehler wird die Verwaltung gesperrt,
um unbeabsichtigte Datenverluste zu vermeiden.

Der zusätzlich im Projektverzeichnis `letz_fetz/`
enthaltene Prompt-Datenbestand ist von der tatsächlich
eingebundenen LF_SHORTPROMPTS-Verwaltung zu unterscheiden.

### Eigenständiger Start

```text
LF_SHORTPROMPTS/START_LF_SHORTPROMPTS.bat
```

Alternativ aus dem Hauptverzeichnis:

```bash
python -B LF_SHORTPROMPTS/server.py --open-browser
```

Der eigenständige Server verwendet:

```text
http://127.0.0.1:8765/
```

Die eigenständige und integrierte Anwendung sollten
nicht gleichzeitig dieselbe JSON-Datei bearbeiten.

Der frei erstellte Promptgenerator-Entwurf wird
nicht dauerhaft gespeichert.

---

## 8. LETZ_BOOKMARK

LETZ_BOOKMARK ist eine lokale Anwendung zur Verwaltung
und Organisation exportierter Browser-Lesezeichen.

### Unterstütztes Austauschformat

```text
Netscape Bookmark HTML
```

Dieses Format wird von verbreiteten Desktop-Browsern
für den Import und Export von Lesezeichen verwendet.

### Einsatzbereiche

- Zusammenführen mehrerer Lesezeichensammlungen.
- Neuorganisation umfangreicher Lesezeichenbestände.
- Erstellen eigener Ordnerstrukturen.
- Identifikation identischer URLs.
- Vorbereitung eines browserübergreifenden Imports.
- Erstellung einer gemeinsamen HTML-Lesezeichendatei.

### Importfunktionen

- Import einzelner HTML-Dateien.
- Import mehrerer HTML-Dateien.
- Übernahme verschachtelter Ordnerstrukturen.
- Übernahme leerer Ordner.
- Übernahme von Lesezeichen.
- Übernahme vorhandener Beschreibungen.
- Berücksichtigung unterstützter Metadaten.
- Darstellung importierter Quelldateien.
- Auf- und Zuklappen von Ordnern.

### Organisationsfunktionen

| Funktion | Beschreibung |
|---|---|
| ALLE ÜBERNEHMEN | Sämtliche importierten Einträge kopieren |
| ÜBERNEHMEN | Ausgewählte Datei, Ordner oder Lesezeichen kopieren |
| NEUER ORDNER | Ordner erstellen |
| UNTERORDNER | Untergeordneten Ordner erstellen |
| HAUPTEBENE WÄHLEN | Zielauswahl auf die Hauptebene setzen |
| NAME | Beschriftung ändern |
| VERSCHIEBEN | Eintrag an eine andere Position verschieben |
| LÖSCHEN | Ausgewählten Eintrag entfernen |
| HTML EXPORTIEREN | Fertige Lesezeichenstruktur exportieren |

### Drag-and-drop

- Kopieren von der Quellstruktur in die Zielstruktur.
- Verschieben innerhalb der Zielstruktur.
- Ändern der Reihenfolge.
- Verschieben vollständiger Ordner.
- Verschieben einzelner Lesezeichen.
- Erhaltung der Ordnerhierarchie.
- Schutz vor zyklischen Ordnerstrukturen.

Ein Ordner kann nicht in sich selbst oder einen
seiner eigenen Unterordner verschoben werden.

### Kontextmenü und Tastatur

Ordner können zusätzlich über ein Kontextmenü
bearbeitet werden.

Mit Strg+Y kann der ausgewählte Zielordner
umbenannt werden.

Die separaten Bearbeitungsbuttons ermöglichen
die Nutzung auch ohne Drag-and-drop.

### Duplikaterkennung

Die Duplikaterkennung berücksichtigt exakt
übereinstimmende URL-Zeichenfolgen.

Identische URLs werden rot markiert.

Duplikate innerhalb geschlossener Ordner
werden bei der Gesamtanzahl berücksichtigt.

Es erfolgt keine:

- Automatische Löschung.
- URL-Normalisierung.
- Automatische Weiterleitungsanalyse.
- Überprüfung der Erreichbarkeit von Webseiten.

### Unterstützte Metadaten

Unter anderem:

```text
ADD_DATE
LAST_MODIFIED
ICON
ICON_URI
PERSONAL_TOOLBAR_FOLDER
TAGS
```

Auch Beschreibungen, HTML-Entities, Unicode-Zeichen
und unterstützte Trennlinien werden berücksichtigt.

Nicht unterstützte oder ausführbare HTML-Attribute
werden nicht als Bestandteil der Benutzeroberfläche
ausgeführt.

### Export

Die standardmäßig vorgesehene Exportdatei lautet:

```text
LETZ_Bookmarks.html
```

Diese kann über den jeweiligen Lesezeichenmanager
eines unterstützten Browsers importiert werden.

Beispiele:

- Google Chrome.
- Microsoft Edge.
- Mozilla Firefox.

Die tatsächliche Zuordnung zu browserspezifischen
Standardordnern wird vom Zielbrowser bestimmt.

### Sicherheit und Datenhaltung

Importierte URLs werden nicht automatisch geöffnet.

Die ursprünglichen HTML-Dateien bleiben unverändert.

Bearbeitete Lesezeichen befinden sich während der
Sitzung im Arbeitsspeicher.

Nicht exportierte Änderungen gehen beim Beenden oder
beim entsprechenden Neuladen verloren.

Der HTTP-Dienst verwendet ausschließlich die
lokale Loopback-Schnittstelle.

Die Anfragegröße ist auf 128 MiB je Importdatei
beziehungsweise Exportanfrage begrenzt.

### Eigenständiger Start

```text
LETZ_BOOKMARK/Start_BOOKMARK.bat
```

Alternativ:

```bash
cd LETZ_BOOKMARK
python -B main.py
```

Das eigenständige LETZ_BOOKMARK benötigt keine
zusätzlichen externen Python-Pakete.

---

## 9. LETZ MP4 CONVERTER

LETZ MP4 CONVERTER kombiniert zwei spezialisierte
Audiowerkzeuge in einer gemeinsamen Oberfläche:

1. MP4_TO_MP3.
2. MP3_TRIMMER.

Der enthaltene ursprüngliche Werkzeugstand ist 1.0.5,
ergänzt um die Integration in LETZ_FETZ.

Die Medienverarbeitung erfolgt über FFmpeg.

---

### 9.1 MP4_TO_MP3

MP4_TO_MP3 extrahiert die erste Audiospur aus MP4-Dateien
und erzeugt hochwertige MP3-Dateien.

### Eingabeoptionen

- Einzelne MP4-Datei.
- Mehrere MP4-Dateien.
- Vollständiger Ordner.
- Rekursive Verarbeitung von Unterordnern.

Eigene Ausgabeordner und erkannte temporäre
Arbeitsverzeichnisse werden bei der rekursiven Suche
nicht erneut als reguläre Quellen verarbeitet.

### Audio-Kodierung

| Eigenschaft | Einstellung |
|---|---|
| Ausgabeformat | MP3 |
| Encoder | libmp3lame |
| Bitratenmodus | VBR |
| Qualitätsstufe | Q0 |
| Audiospur | Erste Audiospur der MP4-Datei |

### Funktionsumfang

- Analyse der ausgewählten Mediendateien.
- Überprüfung der Dateilesbarkeit.
- Ermittlung der Audiodauer.
- Automatische Warteschlangenverwaltung.
- Parallele Konvertierung unabhängiger Dateien.
- Individuelle Fortschrittsanzeige.
- Anzeige von Verarbeitungsfehlern.
- Extraktion unterstützter Metadaten.
- Übernahme eingebetteter Titelbilder.
- Automatische Dateibenennung.
- Ausgabevalidierung.
- Anzeige erzeugter MP3-Dateien.
- Wiederholung fehlgeschlagener Aufträge.

### Metadatenverarbeitung

Soweit im MP3-Zielformat unterstützt, werden
vorhandene Metadaten übernommen.

Dazu gehören insbesondere:

- Titelinformationen.
- Globale Medienmetadaten.
- Eingebettete Titelbilder.
- Unterstützte ID3-Informationen.

Wenn kein Titel vorhanden ist, wird der Dateiname
als Titel verwendet.

### Cover-Verarbeitung

Vorhandene eingebettete JPEG- und PNG-Titelbilder
können übernommen werden.

Andere erkannte Coverformate können bei Bedarf
in JPEG konvertiert werden.

Falls kein geeignetes Cover vorhanden ist,
wird das mitgelieferte Platzhalterbild verwendet.

Normale Einzelbilder aus dem Videostream gelten
nicht automatisch als eingebettetes Titelbild.

### Fortschritt und Ausgabeprüfung

Der Fortschritt wird anhand der von FFmpeg
verarbeiteten Medienzeit bestimmt.

100 Prozent werden erst nach erfolgreicher
Verarbeitung und Ausgabeprüfung gemeldet.

Die Ausgabeprüfung berücksichtigt:

- Vorhandensein einer MP3-Audiospur.
- Ausgabedauer.
- Eingebettetes Cover.
- Erfolgreiche Dateierstellung.

Toleranzen für MP3-Encoder-Padding und
Container-Zeitangaben werden berücksichtigt.

### Ausgabeordner

```text
LETZ_MP3_KONVERTIERT/
```

Innerhalb einer Programmsitzung wird ein
gemeinsamer Ausgabeordner verwendet.

Bei der ersten erfolgreichen Ordnerauswahl wird
dieser im ausgewählten Hauptordner angelegt.

Bei einer Einzel- oder Mehrfachdateiauswahl befindet
er sich neben der ersten gültigen ausgewählten Quelle.

Später hinzugefügte Dateien verwenden denselben
Ausgabeordner der laufenden Sitzung.

Vorhandene Ausgabedateien werden nicht überschrieben.

### Listenverwaltung

#### Warteschlange leeren

Entfernt die sichtbaren MP4-Aufträge aus der
Programmsitzung, soweit die aktuelle Verarbeitung
dies zulässt.

#### MP3-Liste leeren

Entfernt die sichtbaren MP3-Ergebnisse aus der
Oberfläche.

Die Dateien auf dem Datenträger bleiben erhalten.

### Besondere Dateipfade

Bei bestimmten FFmpeg-Pfadzugriffsfehlern kann
automatisch ein alternativer Zugriff über einen
temporären ASCII-Dateinamen versucht werden.

Wenn möglich, verwendet das Werkzeug einen Hardlink.

Ist dies nicht möglich, kann eine temporäre Kopie
der Quelldatei erstellt werden.

Dafür kann zusätzlicher Speicherplatz erforderlich sein.

---

### 9.2 MP3_TRIMMER

MP3_TRIMMER ist ein Audiowerkzeug zur präzisen Auswahl
und Extraktion bestimmter Bereiche einer MP3-Datei.

### Funktionsumfang

- MP3-Datei auswählen.
- Audiodauer analysieren.
- Audio-Wellenform erzeugen.
- Schnittanfang festlegen.
- Schnittende festlegen.
- Wiedergabeposition festlegen.
- Schnittmarkierungen mit der Maus verschieben.
- Touch-Bedienung der Markierungen.
- Numerische Eingabe von Start- und Endzeit.
- Anzeige der ausgewählten Schnittdauer.
- Vollständige Audiowiedergabe.
- Wiedergabe des ausgewählten Bereichs.
- Wiedergabe stoppen.
- Markierten Ausschnitt exportieren.
- Unterstützte Metadaten übernehmen.
- Ausgabedatei überprüfen.

### Wellenform

Die Wellenform basiert auf dekodierten Audiosamples.

Die tatsächlichen positiven und negativen Sample-Spitzen
werden für die grafische Darstellung zusammengefasst.

Die Anzeige verwendet bis zu 3600 Darstellungsintervalle.

Sie dient als Audioübersicht und ist kein
Einzel-Sample-Oszillogramm.

### Schnittmarkierungen

| Markierung | Funktion |
|---|---|
| IN | Beginn des zu exportierenden Audiobereichs |
| OUT | Ende des zu exportierenden Audiobereichs |
| POS | Aktuelle Wiedergabeposition |

Die Markierungen können unabhängig voneinander
positioniert werden.

IN und OUT dürfen sich nicht überkreuzen.

### Tastatursteuerung

| Taste | Funktion |
|---|---|
| Pfeiltasten | Positionsänderung um 100 ms |
| Bild auf / Bild ab | Positionsänderung um 5 Sekunden |
| Pos1 | Anfang beziehungsweise zulässige Untergrenze |
| Ende | Ende beziehungsweise zulässige Obergrenze |

### Zeitgenauer Schnitt

Die Schnittgrenzen werden auf Grundlage der
tatsächlich dekodierten Audiosamples berechnet.

Die Anzeige erfolgt mit Millisekundenauflösung.

Die Berechnung verwendet einen eingeschlossenen
Startpunkt und einen ausgeschlossenen Endpunkt.

### Mindestdauer

Die reguläre Mindestdauer des exportierten
MP3-Ausschnitts beträgt 50 Millisekunden.

Bei kürzeren Dateien wird der gesamte
verfügbare Audiobereich berücksichtigt.

### Audio-Vorschau

#### Vollständige Wiedergabe

Die Original-MP3 wird über einen lokalen
HTTP-Medienpfad bereitgestellt.

HTTP-Byte-Range-Anfragen ermöglichen die
positionsbezogene Wiedergabe.

#### Bereichswiedergabe

Der ausgewählte Bereich wird durch FFmpeg
als PCM-WAV-Audiostream bereitgestellt.

Es ist dafür keine vollständige temporäre
WAV-Datei erforderlich.

Falls der eingebettete Browser die MP3-Quelle
nicht direkt dekodieren kann, kann die
vollständige Vorschau ebenfalls als WAV erfolgen.

Dieser Fallback unterliegt der WAV-RIFF-Größengrenze
von ungefähr 4 GiB und ist nicht beliebig seekbar.

### Export

Der exportierte Audiobereich wird gespeichert in:

```text
TRIMMED/
```

Dieser Ordner befindet sich neben der
ausgewählten Original-MP3.

Die Ausgabe verwendet:

- MP3.
- libmp3lame.
- VBR Q0.
- Ursprüngliche Samplerate, soweit unterstützt.
- Ursprüngliche Kanalanzahl, soweit unterstützt.

Nach der Kodierung wird die dekodierte Sampleanzahl
gegen den vorgesehenen Schnittbereich überprüft.

Fehlerhafte Ergebnisse werden nicht als
erfolgreiche Ausgabedateien veröffentlicht.

### Metadaten

Soweit unterstützt, werden unter anderem übernommen:

- Titel.
- Interpret.
- Album.
- Kommentare.
- Liedtexte.
- Benutzerdefinierte Tags.
- ID3v1.
- ID3v2.
- APEv2.
- Eingebettete Titelbilder.

Zeitabhängige Kapitel und synchronisierte Liedtexte
werden soweit unterstützt an den neuen Ausschnitt angepasst.

Ungültig gewordene technische Informationen
werden entfernt oder neu berechnet.

### Technischer Hinweis

MP3 ist ein verlustbehaftetes Audioformat.

Für einen präzisen samplebasierten Schnitt ist
eine erneute MP3-Kodierung erforderlich.

Der Export ist daher kein verlustfreier
MP3-Frame-Kopiervorgang.

### Eigenständiger Start des Medienwerkzeugs

```text
LETZ_MP4_CONVERTER/START_LETZ.bat
```

Alternativ:

```bash
cd LETZ_MP4_CONVERTER
python -m pip install -r requirements.txt
python -B main.py
```

---

## 10. LETZ BEDJ

![LETZ BEDJ](LETZ_BEDJ/web/Logo.png)

**BETA_V0.7.1**

LETZ BEDJ ist ein lokales Audio- und Video-Wiedergabesystem
mit zwei unabhängig steuerbaren Decks, Medienbibliothek,
Playlist, Wellenformdarstellung und automatisierten
Medienübergängen.

In der integrierten LETZ_FETZ-Anwendung verwendet
BEDJ native libmpv-Instanzen zur direkten Wiedergabe
der ursprünglichen Mediendateien.

### Unterstützte Medienformate

```text
MP3
MP4
```

Die tatsächlich abspielbaren Audio- und Video-Codecs
hängen von der verwendeten Wiedergabeengine ab.

### Systemübersicht

| Bereich | Funktion |
|---|---|
| Deck A | Unabhängige Audio- und Videowiedergabe |
| Deck B | Unabhängige Audio- und Videowiedergabe |
| Medienbibliothek | Verwaltung importierter Mediendateien |
| Playlist | Organisation der Wiedergabereihenfolge |
| Waveformen | Grafische Darstellung der Audiodaten |
| Übergänge | Automatische Medienwechsel |
| LIVE-VIDEO | Zentrale Medienausgabe |
| Bild in Bild | Separates Wiedergabefenster |
| Tab-Player | Zusätzliche Playeransicht |
| LIBMPV | Einrichtung der nativen Wiedergabebibliothek |

---

### 10.1 Dual-Deck-System

Deck A und Deck B können unabhängig voneinander
mit MP3- oder MP4-Dateien belegt werden.

### Deckfunktionen

- Mediendatei laden.
- Wiedergabe starten.
- Wiedergabe pausieren.
- Wiedergabe fortsetzen.
- Wiedergabe stoppen.
- Wiedergabeposition verändern.
- Aktuellen Medienstatus anzeigen.
- Titelinformationen anzeigen.
- Titelbild darstellen.
- Videobild darstellen.
- Wiedergabeposition mit der Wellenform synchronisieren.

### Transportfunktionen

| Funktion | Beschreibung |
|---|---|
| PLAY | Wiedergabe starten oder fortsetzen |
| PAUSE | Wiedergabe anhalten |
| STOP | Wiedergabe beenden und Position zurücksetzen |

Die beiden Decks können unterschiedliche
Medien gleichzeitig wiedergeben.

Eine neue Deckzuweisung ersetzt ausschließlich
das bisher auf diesem Deck geladene Medium.

Die Medienbibliothek bleibt dabei unverändert.

---

### 10.2 Medienbibliothek

Die Medienbibliothek verwaltet die importierten
Originalpfade der Mediendateien.

### Importmöglichkeiten

- Einzelne MP3-Dateien.
- Mehrere MP3-Dateien.
- Einzelne MP4-Dateien.
- Mehrere MP4-Dateien.
- Gemischte MP3- und MP4-Auswahl.
- Vollständige Medienordner.
- Rekursive Ordnerimporte.

### Bibliotheksfunktionen

- Anzeige des Medientyps.
- Anzeige des Titels.
- Anzeige des Originalpfads.
- Zuweisung zu Deck A.
- Zuweisung zu Deck B.
- Übernahme in die Playlist.
- Drag-and-drop.
- Bibliothek leeren.
- Kennzeichnung bereits in der Playlist enthaltener Medien.

Mehrfache Importe derselben Mediendatei
sind möglich.

Das Leeren der Bibliothek entfernt die
angezeigten Einträge, nicht die Originaldateien.

---

### 10.3 Waveformen

Für beide Decks werden separate
Audio-Wellenformen dargestellt.

### Funktionen

- Visualisierung dekodierter Audiodaten.
- Darstellung der aktuellen Medienposition.
- Anzeige der Gesamtdauer.
- Grafische Kennzeichnung abgespielter Bereiche.
- Änderung der Wiedergabeposition.
- Darstellung von Überlappungsbereichen.
- Synchronisation mit dem Medienzustand.

Die Analyse verwendet FFmpeg und NumPy.

Die ermittelten Audiodaten werden für die
Wellenformdarstellung auf geeignete
Darstellungsintervalle reduziert.

Die Waveformen dienen der Mediennavigation
und visuellen Orientierung.

---

### 10.4 Playlist

Die Playlist ermöglicht eine organisierte
Wiedergabe mehrerer MP3- und MP4-Dateien.

### Playlist-Funktionen

- Medien hinzufügen.
- Medien mehrfach hinzufügen.
- Reihenfolge verändern.
- Drag-and-drop-Sortierung.
- Titel nach oben verschieben.
- Titel nach unten verschieben.
- Einzelnen Titel entfernen.
- Gesamte Playlist leeren.
- Wiedergabe ab einem ausgewählten Titel starten.
- Automatische Deckzuweisung.
- Anzeige der Titellänge.
- Anzeige des Wiedergabestatus.
- Anzeige des aktuellen Titels.
- Anzeige des nächsten Titels.
- Anzeige der Anzahl gespielter Titel.
- AUTOPLAY.
- AUTO-ENTFERNEN.

### Automatische Deckfolge

Die Playlist ordnet aufeinanderfolgende Titel
abwechselnd den beiden Decks zu.

Beispiel:

```text
Titel 1 → Deck A
Titel 2 → Deck B
Titel 3 → Deck A
Titel 4 → Deck B
Titel 5 → Deck A
Titel 6 → Deck B
```

Der ausgewählte Starttitel beginnt die neue
Playlistfolge grundsätzlich auf Deck A.

### Wiedergabestatus

```text
WARTET
GELADEN
SPIELT
PAUSIERT
GESPIELT
FEHLER
```

### AUTOPLAY

Bei aktiviertem AUTOPLAY wird die
automatische Wiedergabefolge verwendet.

Die Deckzuweisungen erfolgen entsprechend
der aktuellen Playlistenreihenfolge.

Ohne aktiviertes AUTOPLAY können die Decks
manuell gestartet werden.

Pause und Stop werden nicht als natürliches
Medienende behandelt.

### AUTO-ENTFERNEN

Bei aktivierter Funktion werden bereits
abgespielte Einträge automatisch aus der
Playlist entfernt.

Die zugehörigen Dateien bleiben auf dem
Datenträger und in der Medienbibliothek erhalten.

### Playlist-Speicherung

Die Playlist ist Bestandteil der laufenden
Programmsitzung.

Eine dauerhafte Playlist-Datenbank oder
automatische Wiederherstellung nach dem
Neustart ist nicht implementiert.

---

### 10.5 Medienübergänge

LETZ BEDJ unterstützt drei unterschiedliche
Übergangsarten zwischen Deck A und Deck B.

### Übergang 1 – Crossfade

Beim Crossfade wird die Lautstärke des
ausgehenden Decks schrittweise reduziert.

Gleichzeitig wird die Lautstärke des
eingehenden Decks schrittweise erhöht.

Dadurch entsteht ein überlappender
Medienübergang.

### Übergang 2 – Direkter Wechsel

Das nachfolgende Medium beginnt nach dem
natürlichen Ende des vorherigen Mediums.

Es erfolgt keine geplante zeitliche Überlappung.

### Übergang 3 – Überlappung

Beide Decks können während des definierten
Übergangszeitraums gleichzeitig mit voller
Lautstärke wiedergegeben werden.

Eine automatische Pegelnormalisierung
ist für diesen Modus nicht implementiert.

### Übergangseinstellungen

| Eigenschaft | Wert |
|---|---|
| Minimale Überlappungsdauer | 1 Sekunde |
| Maximale Überlappungsdauer | 20 Sekunden |
| Standarddauer | 3 Sekunden |
| Standardübergangsart | Crossfade |
| Standardzustand | Ausgeschaltet |

Bei kurzen Medien können die tatsächlichen
Übergangszeiten automatisch begrenzt werden.

Decoder-, Puffer- und Systemverzögerungen können
die tatsächlich erreichte Übergangsdauer beeinflussen.

Samplegenaue, garantiert lückenlose Übergänge
werden nicht zugesichert.

---

### 10.6 Titelbilder

LETZ BEDJ liest eingebettete MP3-Titelbilder
über Mutagen aus den vorhandenen Metadaten.

Unterstützt werden abhängig von der Darstellbarkeit:

- JPEG.
- PNG.
- GIF.
- WEBP.
- BMP.

Vorhandene Frontcover werden bevorzugt.

Falls kein unterstütztes Titelbild vorhanden ist,
wird das Projektlogo als Ersatzdarstellung verwendet.

Externe verlinkte Titelbilder werden nicht
automatisch aus dem Internet geladen.

---

### 10.7 Zentrale Videoausgabe

Die zentrale LIVE-VIDEO-Ansicht stellt den
aktuell zugeordneten Medieninhalt dar.

Bei MP4-Dateien kann das Videobild
angezeigt werden.

Bei MP3-Dateien kann das zugehörige
Titelbild dargestellt werden.

Die Videoausgabe ist mit dem Wiedergabezustand
der beiden Decks verbunden.

Die integrierte native Wiedergabe verwendet
OpenGL-basierte Videoausgaben.

---

### 10.8 Bild-in-Bild und separate Player

LETZ BEDJ bietet zusätzliche Playeransichten.

#### Bild in Bild

In der integrierten Qt-Anwendung wird eine
separate native Playeransicht mit einer
Always-on-top-Funktion verwendet.

#### Tab-Player

Der Tab-Player stellt eine zusätzliche
Medienansicht bereit.

Im integrierten Modus erfolgt die
Darstellung über native Playerfenster.

In der eigenständigen Browseranwendung
wird die entsprechende Browseransicht verwendet.

### Funktionen der zusätzlichen Player

- Darstellung des laufenden Videos.
- Darstellung des aktuellen Titelbilds.
- Größenänderung.
- Separate Fensterdarstellung.
- Vollbildfunktionen abhängig vom Player-Modus.
- Synchronisation mit der zentralen Medienausgabe.

Die zusätzliche Darstellung soll die vorhandenen
Medienbilder wiederverwenden, statt eine weitere
unabhängige Audiowiedergabe zu erzeugen.

---

### 10.9 Native libmpv-Wiedergabe

Seit der LETZ_FETZ-Integration ab Version 1.12.0
wird die integrierte BEDJ-Wiedergabe durch
native libmpv-Instanzen realisiert.

Version 1.12.1 ergänzt eine Korrektur der
OpenGL-Y-Achsenausrichtung.

### Technische Eigenschaften

- Zwei unabhängige libmpv-Decks.
- Direkter Zugriff auf die Originaldateien.
- Native Audio-Dekodierung.
- Native Video-Dekodierung.
- Positionsbezogene Mediensteuerung.
- Native OpenGL-Videoausgabe.
- Automatische Auswahl geeigneter Hardwaredekodierung.
- Softwarebasierter Fallback, soweit verfügbar.
- Gemeinsame Nutzung gerenderter Videotexturen.
- Qt-WebChannel-Anbindung der HTML-Steuerung.
- Ereignisbasierte Übermittlung der Medienzustände.

### Unterschied zur historischen Browser-Wiedergabe

Die integrierte Wiedergabe benötigt keine
vollständige vorherige WebM-Konvertierung.

Es werden keine vollständigen temporären
WebM-Wiedergabedateien als regulärer
nativer Wiedergabeweg erzeugt.

Die Audio- und Videodaten werden im nativen
Modus nicht über HTML-Medienelemente übertragen.

Eine feste historische Begrenzung auf
1280 × 720 Pixel beziehungsweise 30 FPS
ist im aktuellen nativen Wiedergabeweg
nicht vorgesehen.

Die tatsächliche Ausgabequalität wird unter
anderem bestimmt durch:

- Originalmedium.
- Codec.
- Grafikkarte.
- Grafiktreiber.
- libmpv-Build.
- Verfügbare Hardwaredekodierung.
- Größe der sichtbaren Ausgabefläche.

Eine erfolgreiche GPU-Beschleunigung ist von
der jeweiligen Systemkonfiguration abhängig.

---

### 10.10 L.E.T.Z.SEEMOVIE

Die BEDJ-Oberfläche enthält zusätzlich
den Menüpunkt:

```text
L.E.T.Z.SEEMOVIE
```

Dieser Bereich ist derzeit ein Platzhalter.

Eine eigenständige SEEMOVIE-Funktionalität
ist in der vorliegenden Version nicht implementiert.

---

### 10.11 Eigenständiger BEDJ-Start

```text
LETZ_BEDJ/Start.bat
```

Alternativ aus dem BEDJ-Verzeichnis:

```bash
cd LETZ_BEDJ
python bootstrap.py
```

Der Bootstrap prüft die benötigten
Python-Abhängigkeiten.

Fehlende Bibliotheken können automatisch
in die installierte System-Python-Umgebung
installiert werden.

### Eigenständige requirements.txt

```text
numpy>=1.26,<3
mutagen>=1.47,<2
```

Der Bootstrap unterstützt keine aktive
virtuelle Python-Umgebung.

Für eine automatische Erstinstallation
sind Internetzugang und ausreichende
Installationsberechtigungen erforderlich.

Die eigenständige BEDJ-Anwendung verwendet
weiterhin eine browserbasierte Medienwiedergabe.

Dabei ist die tatsächliche Codec-Unterstützung
des verwendeten Browsers entscheidend.

Die native libmpv-Wiedergabe betrifft die
integrierte LETZ_FETZ-Oberfläche.

---

## Auflösung und Skalierung

LETZ_FETZ bietet eine eigene Auflösungsauswahl
für die grafische Benutzeroberfläche.

### Unterstützte Einstellungen

| Auflösung |
|---|
| STANDARD – SYSTEM |
| 1024 × 768 |
| 1280 × 720 |
| 1280 × 800 |
| 1366 × 768 |
| 1440 × 900 |
| 1600 × 900 |
| 1680 × 1050 |
| 1920 × 1080 |
| 1920 × 1200 |
| 2560 × 1440 |
| 2560 × 1600 |
| 3840 × 2160 |

### Skalierungsfunktionen

- Anpassung des Hauptfensters.
- Anpassung der Schriftgrößen.
- Anpassung der Bedienelemente.
- Anpassung der Dialoge.
- Anpassung der Tabellenansichten.
- Proportionale Skalierung der nativen Oberfläche.
- Berücksichtigung der verfügbaren Bildschirmfläche.

Die Skalierung basiert auf einem
Grundlayout von 1240 × 820 Pixeln.

Bei Auswahl einer benutzerdefinierten Auflösung
wird ein gemeinsamer Skalierungsfaktor verwendet.

### Speicherung

Die ausgewählte Einstellung wird gespeichert in:

```text
einstellungen.json
```

Beispiel:

```json
{
  "aufloesung": "1920x1080"
}
```

Wenn die Datei fehlt oder ungültig ist, wird
die Standard-Systemeinstellung verwendet.

### Neustart

Die vollständige Qt-Skalierung wird beim
Programmstart eingerichtet.

Eine geänderte Auflösung wird deshalb nach
einem Neustart wirksam.

Nicht gespeicherte Werkzeugdaten können
durch einen Neustart verloren gehen.

---

## Technische Architektur

LETZ_FETZ verwendet eine hybride,
modulare Anwendungsarchitektur.

### Architekturübersicht

```mermaid
flowchart TD
    A["LETZ_FETZ"] --> B["Python main.py"]
    B --> C["PySide6 / Qt 6"]
    C --> D["Zentrales Hauptmenü"]

    D --> E["Native Qt-Werkzeuge"]
    D --> F["Qt WebEngine"]

    E --> G["Bildwerkstatt"]
    E --> H["Termin-Tool"]
    E --> I["Calculator"]
    E --> J["Tableviewer"]
    E --> K["LF_SHORTPROMPTS"]

    G --> L["Pillow"]
    G --> M["NumPy / OpenCV"]
    G --> N["Multiprocessing"]

    F --> O["LETZ_BOOKMARK"]
    F --> P["LETZ MP4 CONVERTER"]
    F --> Q["LETZ BEDJ"]

    P --> R["FFmpeg / FFprobe / FFplay"]
    Q --> R
    Q --> S["Qt WebChannel"]
    S --> T["Native libmpv-Decks"]
    T --> U["Audio / OpenGL-Videoausgabe"]
```

### Native Qt-Werkzeuge

Die folgenden Bereiche verwenden native
Python-/Qt-Bedienelemente:

- Bildkomprimierung.
- Bildkonverter.
- Komprimierung und Konverter.
- TERMIN-TOOL.
- CALCULATOR.
- TABLEVIEWER.
- LF_SHORTPROMPTS.

### Eingebettete Weboberflächen

Die folgenden Bereiche verwenden lokal
eingebettete HTML-Oberflächen:

- LETZ_BOOKMARK.
- LETZ MP4 CONVERTER.
- LETZ BEDJ.

Die Integration erfolgt über Qt WebEngine.

HTML-, CSS- und JavaScript-Dateien sind
notwendige Laufzeitbestandteile dieser Werkzeuge.

Sie dürfen nicht entfernt werden.

### Lokale HTTP-Kommunikation

Die browserbasierten Werkzeuge verwenden
lokale HTTP-Dienste zur Kommunikation zwischen
Benutzeroberfläche und Python-Backend.

Die Kommunikation erfolgt über lokale
Loopback-Adressen.

Eine externe Serverinstallation ist für den
regulären Programmstart nicht erforderlich.

### Qt WebChannel

Im integrierten LETZ BEDJ stellt Qt WebChannel
die Verbindung zwischen der JavaScript-Steuerung
und der nativen Python-/libmpv-Wiedergabe her.

Dadurch bleiben die vorhandenen Bedienelemente
von der nativen Medienengine getrennt.

### Modulare Initialisierung

Werkzeugseiten werden bedarfsgerecht erzeugt,
wenn die jeweiligen Bereiche aufgerufen werden.

Dadurch müssen nicht sämtliche Werkzeuge bereits
beim Start vollständig initialisiert werden.

---

## Performance und Ressourcenverwaltung

LETZ_FETZ verwendet unterschiedliche
Verarbeitungsverfahren entsprechend
dem jeweiligen Aufgabenbereich.

### Automatische CPU-Erkennung

Die Anzahl verfügbarer logischer CPU-Threads
wird automatisch ermittelt.

Das reguläre Worker-Budget entspricht der
Anzahl verfügbarer logischer Threads minus eins.

Mindestens ein Worker bleibt verfügbar.

| Verfügbare Threads | Reguläres Worker-Budget |
|---:|---:|
| 1 | 1 |
| 2 | 1 |
| 4 | 3 |
| 8 | 7 |
| 16 | 15 |
| 32 | 31 |
| 64 | 63 |

Das tatsächliche Maß der Parallelität hängt
zusätzlich von Aufgabenanzahl, Codec,
Betriebssystem und Hardware ab.

Für den Python-Prozesspool der Bildstapel
gilt unter Windows eine Obergrenze von
61 gleichzeitig eingesetzten Worker-Prozessen.

### Multiprocessing

Unabhängige Bildverarbeitungsaufträge
werden über separate Prozesse verarbeitet.

Dies ermöglicht die parallele Nutzung
mehrerer CPU-Kerne.

### Multithreading

Threads werden unter anderem eingesetzt für:

- Vorschaubilderstellung.
- Medienanalyse.
- Hintergrundaufgaben.
- Dateiverarbeitung.
- Lokale HTTP-Kommunikation.
- Fortschrittsverwaltung.
- Unabhängige Medienaufträge.

### Begrenzte Aufgabenwarteschlangen

Für bestimmte parallele Verarbeitungspfade
wird die Anzahl vorgemerkter Aufgaben begrenzt.

Bei Bildstapeln und Vorschaubildern entspricht
die maximale Anzahl offener vorgemerkter
Aufträge grundsätzlich dem Doppelten
der aktiven Worker-Anzahl.

Dadurch wird verhindert, dass sämtliche
Aufgaben eines sehr großen Dateibestands
gleichzeitig im Executor vorgemerkt werden.

### Fortschrittsverwaltung

Fortschrittsmeldungen werden bei der
Vorschaubildverarbeitung gebündelt.

Die reguläre Aktualisierungsrate ist auf
höchstens 20 Meldungen pro Sekunde
zuzüglich Abschlussmeldung begrenzt.

Dadurch wird die grafische Benutzeroberfläche
bei umfangreichen Dateibeständen entlastet.

### Bildverarbeitung

- Optimierte Kodierungsparameter.
- Native Bildbibliotheken.
- Vektorisierte numerische Berechnungen.
- SIMD-optimierte OpenCV-Funktionen.
- Abgesicherte Interpolationssuche.
- Parallele Verarbeitung unabhängiger Bilder.
- Begrenzung unnötiger Neukodierungen.

### Großzahlberechnung

- Exakte Python-Ganzzahlen.
- Rekursive Dezimalkonvertierung.
- Divide-and-conquer-Verarbeitung.
- Gemeinsame Berechnung von Quotient und Rest.
- Vermeidung einer zusätzlichen vollständigen
  Großzahlmultiplikation für die Kontrollausgabe.

### Tabellenverarbeitung

- Sequenzieller Datensatzimport.
- Automatische Trennzeichenerkennung.
- Optimierte Erkennung wiederholter Überschriften.
- Qt Model/View-Architektur.
- Seitenbezogene Darstellung.
- Direkte Suche ohne persistenten Index.

### Medienverarbeitung

- Parallele unabhängige Konvertierungsaufträge.
- Gemeinsames Aufgabenbudget innerhalb der Werkzeuge.
- Blockweise Audioanalyse.
- Begrenzte Wellenformauflösung.
- Direkter Medienzugriff.
- Native libmpv-Wiedergabe.
- Automatische Hardwaredekodierung, soweit verfügbar.

### Ressourcenverwaltung

Persistente Berechnungs-Caches, Ergebnisdatenbanken
und dauerhafte Suchindizes sind nicht erforderlich.

Notwendige Laufzeitzustände werden im
Arbeitsspeicher gehalten.

Dazu gehören insbesondere:

- Aktuelle Eingaben.
- Rechenzwischenergebnisse.
- Vorschaubilder.
- Geladene Tabellen.
- Medienzustände.
- Dekodierpuffer.
- Rendertexturen.
- Aktuelle Playlisten.

Diese Laufzeitzustände sind von einem
dauerhaften Berechnungs-Cache zu unterscheiden.

---

## Dateisicherheit und Datenschutz

### Schutz der Quelldateien

Die regulären Bild- und Medienverarbeitungsabläufe
sind so aufgebaut, dass die ursprünglichen
Quelldateien erhalten bleiben.

Neue Ausgaben werden in separate
Zielverzeichnisse geschrieben.

### Behandlung gleichnamiger Dateien

Bei Namenskollisionen werden neue Dateinamen
durch Ergänzungen beziehungsweise Nummerierungen
gebildet.

Beispiel:

```text
bild.png
bild_2.png
bild_3.png
```

Bei gleichnamigen Quellen mit verschiedenen
Dateiformaten können zusätzliche Formatkennungen
verwendet werden.

Beispiel:

```text
bild_png.webp
bild_jpg.webp
```

### Atomare Dateiverarbeitung

Wichtige Speichervorgänge verwenden temporäre
Dateien und anschließende Veröffentlichung
beziehungsweise Ersetzung der Zieldatei.

Dadurch wird das Risiko unvollständig
gespeicherter regulärer Ausgabedateien reduziert.

Bei erzwungenem Prozessabbruch oder
Systemausfall können temporäre Dateien verbleiben.

### Lokale Datenverarbeitung

Die implementierten Werkzeuge benötigen für ihre
regulären Funktionen keine Übertragung persönlicher
Dateien an einen externen Cloud-Dienst.

### Datenbankfreie Architektur

Das Projekt verwendet keine verpflichtende:

- SQL-Datenbank.
- Externe Cloud-Datenbank.
- Benutzerkonten-Datenbank.
- Persistente Suchindex-Datenbank.

### Internetzugriff

Internetzugriff wird insbesondere benötigt für:

- Download des Projekts.
- Installation von Python.
- Installation externer Python-Pakete.
- Download von FFmpeg.
- Download von libmpv.
- Gegebenenfalls Installationsvorgänge der
  eigenständigen Werkzeugstarter.

Nach vollständiger lokaler Einrichtung können
die vorgesehenen lokalen Werkzeuge ohne
dauerhafte Internetverbindung verwendet werden.

---

## Datenhaltung und Ausgabeordner

| Datei oder Verzeichnis | Verwendung |
|---|---|
| LETZ_FETZ_DONE/ | Ergebnisse der Bildwerkstatt |
| LETZ_MP3_KONVERTIERT/ | Konvertierte MP3-Dateien |
| TRIMMED/ | Exportierte MP3-Ausschnitte |
| Termine.txt | Gespeicherte Terminliste auf dem Desktop |
| LETZ_Bookmarks.html | Standardname des Lesezeichenexports |
| einstellungen.json | Gespeicherte Auflösungseinstellung |
| LF_SHORTPROMPTS/prompt_generator_defaults.json | Kurzprompt-Datenbestand |
| LETZ_BEDJ/settings.json | FFmpeg-Pfad |
| LETZ_BEDJ/libmpv_path.txt | Ausgewählter libmpv-Pfad |
| LETZ_MP4_CONVERTER/tools/ffmpeg/ | Importierte FFmpeg-Programme |

### Beispiel Bildverarbeitung

```text
Bilder/
├── foto_1.png
├── foto_2.jpg
├── foto_3.webp
└── LETZ_FETZ_DONE/
    ├── foto_1.webp
    ├── foto_2.webp
    └── foto_3.webp
```

### Beispiel MP4-Konvertierung

```text
Videos/
├── video_1.mp4
├── video_2.mp4
└── LETZ_MP3_KONVERTIERT/
    ├── video_1.mp3
    └── video_2.mp3
```

### Beispiel MP3-Schnitt

```text
Musik/
├── original.mp3
└── TRIMMED/
    └── exportierter_ausschnitt.mp3
```

Die ursprünglichen Dateien bleiben bei diesen
regulären Medienverarbeitungsvorgängen erhalten.

---

## Eigenständige Werkzeugstarts

Mehrere integrierte Werkzeuge können weiterhin
unabhängig von der Hauptanwendung verwendet werden.

| Werkzeug | Windows-Start beziehungsweise Einstiegspunkt |
|---|---|
| LETZ_FETZ | LETZ_FETZ_STARTEN.bat |
| TERMIN-TOOL | TerminTool/start_termin_tool.bat |
| CALCULATOR | CALCULATOR/Rechner.html |
| TABLEVIEWER | TABLEVIEWER/Rechner.html |
| LF_SHORTPROMPTS | LF_SHORTPROMPTS/START_LF_SHORTPROMPTS.bat |
| LETZ_BOOKMARK | LETZ_BOOKMARK/Start_BOOKMARK.bat |
| LETZ MP4 CONVERTER | LETZ_MP4_CONVERTER/START_LETZ.bat |
| LETZ BEDJ | LETZ_BEDJ/Start.bat |

### TERMIN-TOOL

```bash
cd TerminTool
python -B termin_tool.py
```

Benötigt Python mit tkinter.

### CALCULATOR

```text
CALCULATOR/Rechner.html
```

Direkt in einem kompatiblen Browser öffnen.

### TABLEVIEWER

```text
TABLEVIEWER/Rechner.html
```

Direkt in einem kompatiblen Browser öffnen.

### LF_SHORTPROMPTS

```bash
cd LF_SHORTPROMPTS
python -B server.py --open-browser
```

Der eigenständige Starter akzeptiert Python ab 3.9.

### LETZ_BOOKMARK

```bash
cd LETZ_BOOKMARK
python -B main.py
```

Benötigt Python ab 3.10 und einen kompatiblen Browser.

### LETZ MP4 CONVERTER

```bash
cd LETZ_MP4_CONVERTER
python -m pip install -r requirements.txt
python -B main.py
```

Benötigt Python ab 3.10, tkinter, Mutagen
und die erforderlichen FFmpeg-Programme.

Der eigenständige Windows-Starter kann bei
fehlendem Python versuchen, Python 3.13
automatisch über winget zu installieren.

Fehlendes Mutagen kann ebenfalls automatisch
installiert werden.

FFmpeg muss weiterhin separat bereitgestellt werden.

### LETZ BEDJ

```bash
cd LETZ_BEDJ
python bootstrap.py
```

Der Bootstrap prüft NumPy und Mutagen
und installiert fehlende Abhängigkeiten
bei Bedarf in der System-Python-Umgebung.

Die integrierte und eigenständige Version
unterscheiden sich bei der Wiedergabeengine.

---

## Projektstruktur

```text
LETZ_FETZ/
│
├── main.py
├── LETZ_FETZ_STARTEN.bat
├── requirements.txt
├── README.md
├── REGELKATALOG.md
├── PRUEFBERICHT_INTEGRATION.md
│
├── letz_fetz/
│   ├── __init__.py
│   ├── batch.py
│   ├── compressor.py
│   ├── config.py
│   ├── display.py
│   ├── files.py
│   ├── imaging.py
│   ├── masseffect_calc.py
│   ├── masseffect_table.py
│   ├── processor.py
│   ├── progress.py
│   ├── prompt_generator.py
│   ├── prompt_generator_defaults.json
│   ├── quality.py
│   │
│   └── gui/
│       ├── app.py
│       ├── main_window.py
│       ├── bedj_native.py
│       ├── bedj_page.py
│       ├── bookmark_page.py
│       ├── dialogs.py
│       ├── frameless.py
│       ├── icons.py
│       ├── masseffect_pages.py
│       ├── mp4_page.py
│       ├── prompt_page.py
│       ├── shortprompts_page.py
│       ├── termin_page.py
│       ├── theme.py
│       ├── widgets.py
│       └── workers.py
│
├── TerminTool/
│   ├── termin_tool.py
│   ├── Termine.txt
│   ├── start_termin_tool.bat
│   ├── README.txt
│   └── PRUEFBERICHT.txt
│
├── CALCULATOR/
│   ├── Rechner.html
│   ├── README.md
│   ├── assets/
│   ├── css/
│   └── js/
│       ├── buttons/
│       └── functions/
│
├── TABLEVIEWER/
│   ├── Rechner.html
│   ├── README.md
│   ├── assets/
│   ├── css/
│   └── js/
│       ├── buttons/
│       └── functions/
│
├── LF_SHORTPROMPTS/
│   ├── index.html
│   ├── server.py
│   ├── directory.py
│   ├── prompt_generator_defaults.json
│   ├── START_LF_SHORTPROMPTS.bat
│   ├── README.md
│   └── assets/
│
├── LETZ_BOOKMARK/
│   ├── main.py
│   ├── Start_BOOKMARK.bat
│   ├── requirements.txt
│   ├── README.md
│   ├── REGELKATALOG.md
│   ├── backend/
│   │   └── bookmarks/
│   └── frontend/
│       ├── index.html
│       ├── assets/
│       ├── css/
│       └── js/
│
├── LETZ_MP4_CONVERTER/
│   ├── main.py
│   ├── session.py
│   ├── START_LETZ.bat
│   ├── requirements.txt
│   ├── README.md
│   ├── Logo.png
│   ├── app/
│   │   ├── controller.py
│   │   ├── media.py
│   │   ├── server.py
│   │   └── trimmer.py
│   ├── assets/
│   ├── tools/
│   └── web/
│
└── LETZ_BEDJ/
    ├── app.py
    ├── bootstrap.py
    ├── browser_start.py
    ├── dialogs.py
    ├── mpv_native.py
    ├── session.py
    ├── settings.json
    ├── Start.bat
    ├── requirements.txt
    ├── README.md
    ├── REGELKATALOG.md
    └── web/
        ├── index.html
        ├── app.js
        ├── native_media.js
        ├── style.css
        ├── player.html
        ├── player.js
        ├── player.css
        └── Logo.png
```

Die Übersicht konzentriert sich auf die
wesentlichen Projektbestandteile.

Untergeordnete Ressourcen, Initialisierungsdateien
und vorhandene Bytecode-Dateien sind nicht
vollständig einzeln aufgeführt.

### Zentrale Python-Module

| Modul | Aufgabe |
|---|---|
| main.py | Einstiegspunkt der Hauptanwendung |
| config.py | Programmversion, Konstanten und Verarbeitungseinstellungen |
| batch.py | Verwaltung paralleler Bildaufträge |
| compressor.py | Suche geeigneter Kompressionsstufen |
| imaging.py | Bilddekodierung, Bildvorbereitung und Kodierung |
| quality.py | SSIM-basierte Qualitätsbewertung |
| processor.py | Durchführung einzelner Bildaufträge |
| files.py | Dateiverwaltung und Ausgabeplanung |
| progress.py | Fortschritts- und Restzeitverwaltung |
| display.py | Auflösungsverwaltung und Skalierung |
| masseffect_calc.py | Ganzzahlberechnungen |
| masseffect_table.py | CSV- und TXT-Verarbeitung |
| gui/main_window.py | Hauptmenü und Werkzeugnavigation |
| gui/workers.py | Hintergrundverarbeitung der Bildwerkstatt |
| gui/bedj_native.py | Native BEDJ-Integration |
| LETZ_BEDJ/mpv_native.py | Anbindung der libmpv-C-API |

---

## Fehlerbehebung

### Python wird nicht gefunden

Prüfen:

```bash
python --version
```

Alternativ:

```bat
py -3 --version
```

Falls beide Befehle fehlschlagen, muss Python
installiert beziehungsweise korrekt eingerichtet werden.

---

### ModuleNotFoundError

Die erforderlichen Python-Bibliotheken
erneut über die Haupt-`requirements.txt` installieren.

```bash
python -m pip install -r requirements.txt
```

Darauf achten, dass die Bibliotheken für
denselben Python-Interpreter installiert werden,
mit dem LETZ_FETZ gestartet wird.

---

### Qt WebEngine fehlt

Die vollständige PySide6-Installation überprüfen.

```bash
python -m pip show PySide6
```

```bash
python -c "from PySide6.QtWebEngineWidgets import QWebEngineView"
```

Bei fehlender oder beschädigter Installation:

```bash
python -m pip install -r requirements.txt
```

---

### FFmpeg wird nicht erkannt

Überprüfen, ob der gewählte Ordner
sämtliche erforderlichen Programme enthält.

```text
ffmpeg.exe
ffprobe.exe
ffplay.exe
```

Anschließend den korrekten FFmpeg-bin-Ordner
erneut innerhalb des jeweiligen Werkzeugs auswählen.

---

### MP3-Konvertierung schlägt fehl

Mögliche Ursachen:

- MP4 enthält keine Audiospur.
- Quelldatei ist beschädigt.
- Fehlende Leseberechtigung.
- Fehlende Schreibberechtigung.
- FFmpeg wurde nicht korrekt eingerichtet.
- libmp3lame ist nicht verfügbar.
- Unzureichender freier Speicherplatz.

---

### libmpv wird nicht geladen

Mögliche Ursachen:

- DLL fehlt.
- Falsche Prozessorarchitektur.
- Inkompatible Client-API.
- Fehlende Begleitbibliotheken.
- Ungültiger gespeicherter Bibliothekspfad.

Die vollständige libmpv-Distribution entpacken
und die passende Bibliothek erneut über
LIBMPV auswählen.

---

### BEDJ zeigt keine Wellenform

Die FFmpeg-Konfiguration kontrollieren.

Eine funktionierende native Medienwiedergabe
bedeutet nicht automatisch, dass FFmpeg
für die Wellenformanalyse eingerichtet ist.

---

### Keine Videoausgabe

Mögliche Ursachen:

- Nicht unterstützter Codec.
- Inkompatibler libmpv-Build.
- Fehlende Grafiktreiber.
- OpenGL-Probleme.
- Fehlerhafte Mediendatei.
- Probleme der nativen Qt-Integration.

Im eigenständigen Browsermodus muss
zusätzlich die Codec-Unterstützung
des Browsers berücksichtigt werden.

---

### Gewünschte Bildkompression wird nicht erreicht

Die Quelldatei ist möglicherweise bereits
stark komprimiert.

Die gewünschte Reduktion kann dann mit
der vorgesehenen Bildqualität nicht
erreichbar sein.

Das Werkzeug berücksichtigt den
implementierten Qualitätsschutz.

---

### ICO-Konvertierung schlägt fehl

Die Quelldatei muss:

- Eine PNG-Datei sein.
- Tatsächliche Transparenz besitzen.
- Mindestens 1024 × 1024 Pixel groß sein.

---

### Termine werden nicht gespeichert

Überprüfen:

- Wurde SPEICHERN betätigt?
- Ist der Desktop-Ordner beschreibbar?
- Ist ausreichend Speicherplatz verfügbar?
- Ist eine vorhandene Termine.txt gesperrt?

Die Terminverwaltung speichert Änderungen
nicht automatisch bei jeder Eingabe.

---

### Kurzprompts können nicht verändert werden

Überprüfen, ob folgende Datei beschreibbar ist:

```text
LF_SHORTPROMPTS/prompt_generator_defaults.json
```

Bei einer beschädigten JSON-Datei wird die
Verwaltung zum Schutz der Daten gesperrt.

---

### Geänderte Auflösung wird nicht übernommen

Die neue Auflösung wird beim nächsten
Programmstart vollständig angewendet.

LETZ_FETZ nach dem Speichern der
Auflösungseinstellung neu starten.

---

## Bekannte Einschränkungen

- LETZ BEDJ befindet sich weiterhin im Beta-Stadium.
- L.E.T.Z.SEEMOVIE ist ein nicht implementierter Platzhalter.
- Eine vollständige native Windows-/GPU-Abnahme
  der aktuellen BEDJ-Integration ist nicht dokumentiert.
- Die WebEngine-Funktion hängt von der jeweiligen
  Qt- und Systemumgebung ab.
- Die tatsächliche Hardwaredekodierung ist von
  Grafikkarte, Treibern und Mediencodec abhängig.
- Bildkompressionsziele können nicht garantiert
  für jede Quelldatei erreicht werden.
- Die SSIM-Grenze ist ein Qualitätsziel und keine
  universelle Garantie für visuelle Identität.
- Bildkonvertierungen in andere Formate können
  Farbmodell- und Farbtiefenanpassungen erfordern.
- Animierte GIF- und WEBP-Dateien werden bei
  bestimmten Formatkonvertierungen auf das erste
  Einzelbild reduziert.
- HEIC und AVIF sind nicht als reguläre
  Eingangsformate vorgesehen.
- Der Bildkonverter unterstützt keine reguläre
  ICO-Quelldateiauswahl.
- TABLEVIEWER verwendet heuristische
  Trennzeichen- und Überschriftenerkennung.
- Große Tabellen benötigen entsprechend
  verfügbaren Arbeitsspeicher.
- CALCULATOR unterstützt Ganzzahlen,
  jedoch keine allgemeine Gleitkommaarithmetik.
- Termin-Erinnerungen werden als Angaben gespeichert;
  automatische Systembenachrichtigungen fehlen.
- Nicht gespeicherte Termine können verloren gehen.
- Nicht exportierte Lesezeichen können verloren gehen.
- Playlisten werden nicht dauerhaft gespeichert.
- Frei erstellte Promptgenerator-Entwürfe
  werden nicht dauerhaft gespeichert.
- MP3-Schnitt benötigt eine erneute Kodierung.
- Die WAV-Vorschau unterliegt der
  formatspezifischen Größenbeschränkung.
- Die native und browserbasierte BEDJ-Wiedergabe
  besitzen unterschiedliche technische Eigenschaften.
- Änderungen der Auflösung erfordern einen Neustart.
- Externe Medienprogramme und libmpv müssen
  separat bereitgestellt werden.

---

## Versionshistorie

### Version 1.12.2

- Optimierte Verarbeitung großer CSV-Dateien.
- Verbesserte Dezimalkonvertierung großer Ganzzahlen.
- Optimierte Fortschrittsmeldungen.
- Reduzierte Anzahl unnötiger
  Oberflächenaktualisierungen.

### Version 1.12.1

- Korrektur der OpenGL-Y-Achsenausrichtung
  bei der nativen BEDJ-Videoausgabe.

### Version 1.12.0

- Einführung der nativen libmpv-Wiedergabe.
- Zwei native Medien-Decks.
- Qt-WebChannel-Anbindung.
- Native OpenGL-Videoausgabe.
- Wiederverwendung gerenderter Videotexturen.
- Separate native Medienplayer.

### Version 1.11.2

- Historische Einführung einer fortlaufenden
  MP4-Kompatibilitätswiedergabe über VP8-/Opus-Streams.
- Dieser integrierte Wiedergabeweg wurde später
  durch die native libmpv-Wiedergabe ersetzt.

### Version 1.11.1

- Historischer MP4-Kompatibilitätsweg.
- Temporäre WebM-Ersatzwiedergabe bei
  fehlender Browser-Codec-Unterstützung.
- Dieser Wiedergabeweg wurde später ersetzt.

### Version 1.11.0

- Integration von LETZ BEDJ BETA_V0.7.1.
- Erweiterung auf zehn Werkzeugbereiche.
- Integration der Medienbibliothek.
- Integration des Dual-Deck-Systems.
- Integration der Playlist und Medienübergänge.

### Version 1.9.0

- Integration von LETZ_BOOKMARK.

### Version 1.8.0

- Integration von LF_SHORTPROMPTS.

### Version 1.3.0

- Erweiterte Auflösungsverwaltung.
- Anpassungen der Tabellenansicht.
- Einheitliche Werkzeugnavigation.

### Version 1.1.0

- Integration des Termin-Tools.
- Begrenzung paralleler Aufgabenwarteschlangen.
- Erweiterung der Hauptoberfläche.

Diese Übersicht dokumentiert ausgewählte
Integrations- und Entwicklungsschritte.

Weitere historische Details befinden sich
in den README-Dateien der einzelnen Werkzeuge
und im vorhandenen Integrationsprüfbericht.

---

## Prüfstatus

### Quellcodeprüfung

Für den vorliegenden Projektbestand wurden
folgende Syntaxprüfungen durchgeführt:

| Prüfbereich | Ergebnis |
|---|---|
| Python-Dateien | 64 von 64 syntaktisch gültig |
| JavaScript-Dateien | 49 von 49 syntaktisch gültig |
| Hauptversion | 1.12.2 |
| Integrierte Werkzeugbereiche | 10 |
| LF_SHORTPROMPTS-Datenbestand | 847 Einträge |
| LF_SHORTPROMPTS-Kategorien | 54 |

Die Syntaxprüfungen bestätigen keine vollständige
funktionale oder visuelle Programmabnahme.

### Vorhandene Vergleichsmessungen

Die ursprüngliche Projektdokumentation enthält
folgende Vergleichsmessungen unter Windows
mit Python 3.12:

| Prüfbereich | Vorher | Version 1.12.2 |
|---|---:|---:|
| CSV-Import mit 250000 Datensätzen | 1841 ms | 1501 ms |
| Großzahldivision | 147,5 ms | 133,0 ms |
| Fortschrittsmeldungen bei 1000 simulierten Vorschaubildern | 1000 | 7 |

Die Großzahldivision verwendete einen
100000-stelligen Dividenden und einen
50001-stelligen Divisor.

Die Messwerte wurden aus der bestehenden
Projektdokumentation übernommen.

Es handelt sich um lokale Vergleichsmessungen,
nicht um garantierte Laufzeiten auf anderen Systemen.

### Dokumentierte historische Prüfungen

Der Integrationsprüfbericht beschreibt unter anderem:

- Bildverarbeitungstests.
- Qualitätsprüfungen.
- Dateiabläufe.
- Termin-Fachtests.
- Begrenzte Aufgabenwarteschlangen.
- Simulierte libmpv-Schnittstellen.
- Simulierte Qt-WebChannel-Steuerung.
- Reale Medienimporte.
- Metadatenanalyse.
- Wellenformanalyse.
- HTTP-Medienverarbeitung.
- Prüfung der Originaldateiintegrität.

### Offene praktische Prüfungen

Nicht vollständig bestätigt sind insbesondere:

- Native Windows-Ausführung sämtlicher Werkzeuge.
- Vollständige WebEngine-Integration.
- Reale libmpv-Audioausgabe.
- Reale GPU-beschleunigte Videoausgabe.
- Native Crossfade-Komposition.
- Native separate Playerfenster.
- Korrekte Videoausrichtung auf der Zielhardware.
- Vollständige aktuelle Funktionsregression.

Der vorhandene Windows-Prüfstand dokumentiert
außerdem ein Problem bei der Initialisierung
eines isolierten Qt-WebEngine-Profils.

Für die abschließende Produktivfreigabe
ist deshalb ein praktischer Durchlauf auf
der vorgesehenen Zielplattform erforderlich.

Weitere Informationen:

[PRUEFBERICHT_INTEGRATION.md](PRUEFBERICHT_INTEGRATION.md)

---

## Lizenz und Drittanbieterkomponenten

Das Projektarchiv enthält keine eindeutige
projektweite LICENSE-Datei.

Daher wird in dieser Dokumentation keine
bestimmte Lizenz für den gesamten
LETZ_FETZ-Quellcode behauptet.

Die verwendeten Drittanbieterbibliotheken
unterliegen ihren jeweiligen Lizenzbedingungen.

Hierzu gehören insbesondere:

- Python.
- Qt.
- PySide6.
- Pillow.
- NumPy.
- OpenCV.
- Mutagen.
- FFmpeg.
- libmpv.

Für FFmpeg und libmpv können die tatsächlichen
Lizenzbedingungen zusätzlich vom verwendeten
Build und dessen Konfiguration abhängen.

Im Projekt enthaltene Schriftlizenzinformationen
sind separat in den jeweiligen Asset-Verzeichnissen
zu berücksichtigen.

Die Veröffentlichung des Quellcodes auf GitHub
allein stellt keine allgemeine Lizenzfreigabe dar.

---

## Technische Referenzen

### Python

- [Python](https://www.python.org/)
- [Python Downloads](https://www.python.org/downloads/)
- [Python-Dokumentation](https://docs.python.org/3/)
- [Python Multiprocessing](https://docs.python.org/3/library/multiprocessing.html)
- [Python Concurrent Futures](https://docs.python.org/3/library/concurrent.futures.html)
- [Python Ganzzahlen](https://docs.python.org/3/library/stdtypes.html)
- [Python CSV-Verarbeitung](https://docs.python.org/3/library/csv.html)

### Qt und PySide6

- [Qt](https://www.qt.io/)
- [Qt for Python](https://doc.qt.io/qtforpython-6/)
- [Qt WebEngine](https://doc.qt.io/qtforpython-6/overviews/qtwebengine-overview.html)
- [Qt WebChannel](https://doc.qt.io/qt-6/qtwebchannel-index.html)
- [Qt Model/View](https://doc.qt.io/qt-6/model-view-programming.html)

### Bildverarbeitung

- [Pillow](https://python-pillow.org/)
- [NumPy](https://numpy.org/)
- [OpenCV](https://opencv.org/)

### Medienverarbeitung

- [FFmpeg](https://ffmpeg.org/)
- [FFmpeg Downloads](https://ffmpeg.org/download.html)
- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- [FFprobe Documentation](https://ffmpeg.org/ffprobe.html)
- [mpv](https://mpv.io/)
- [mpv Installation](https://mpv.io/installation/)
- [Mutagen](https://mutagen.readthedocs.io/)

### JavaScript und Webtechnologien

- [MDN Web Docs](https://developer.mozilla.org/)
- [JavaScript BigInt](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/BigInt)

### Projektdokumentation

- [Projekt-Regelkatalog](REGELKATALOG.md)
- [Integrationsprüfbericht](PRUEFBERICHT_INTEGRATION.md)
- [CALCULATOR](CALCULATOR/README.md)
- [TABLEVIEWER](TABLEVIEWER/README.md)
- [TERMIN-TOOL](TerminTool/README.txt)
- [LF_SHORTPROMPTS](LF_SHORTPROMPTS/README.md)
- [LETZ_BOOKMARK](LETZ_BOOKMARK/README.md)
- [LETZ MP4 CONVERTER](LETZ_MP4_CONVERTER/README.md)
- [LETZ BEDJ](LETZ_BEDJ/README.md)

---

<div align="center">

# LETZ_FETZ

**Version 1.12.2**

**10 Werkzeugbereiche · Eine gemeinsame Benutzeroberfläche**

**Python · Qt 6 · Pillow · NumPy · OpenCV · FFmpeg · libmpv**

*Modulare Architektur. Lokale Verarbeitung. Spezialisierte Werkzeuge.*

</div>
