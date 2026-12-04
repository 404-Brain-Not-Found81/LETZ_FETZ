TERMIN-TOOL FÜR CHATWIEDERGABE
==============================

Start unter Windows
-------------------
1. Python 3.8 oder neuer für Windows muss installiert sein; tkinter ist Bestandteil der normalen Python-Windows-Installation.
2. start_termin_tool.bat doppelt anklicken.
3. Termine anlegen und anschließend auf "Speichern" klicken.
4. Die Datei Termine.txt wird auf dem Benutzerdesktop gespeichert (auch bei Windows-Desktop-Umleitung). Eine alte Projektdatei wird nur gelesen, solange keine Desktop-Datei vorliegt.
5. Für einen neuen Termin ist die Dauer standardmäßig auf 5 Minuten gesetzt.

Funktionen
----------
- Windows-GUI mit Unicode-/Emoji-Unterstützung.
- Optionales Emoji; ohne Eingabe wird automatisch 📆 verwendet.
- Manuelle Datumseingabe oder Kalenderfenster.
- Manuelle Uhrzeiteingabe oder Uhrzeitfenster.
- Termindauer: Standard 5 Minuten; editierbare Auswahlliste mit Vorgaben
  (1, 5, 10, 15, 20, 30, 45, 60, 90, 120, 180 und 240 Minuten).
  Auch eigene ganzzahlige Minutenwerte von 1 bis 10080 sind zulässig.
- Die Termindauer erscheint in der Terminübersicht und in Termine.txt als
  "Termindauer: 5 Minuten" (beziehungsweise mit dem gewählten Wert).
- Beim Auswählen/Bearbeiten eines Termins wird seine gespeicherte Dauer geladen;
  beim Leeren der Felder bzw. für neue Termine gilt wieder 5 Minuten.
- Bis zu 5 Erinnerungen; jede kann manuell eingegeben oder über ein Auswahlfenster gesetzt werden.
- Ohne Erinnerung wird beim Schreiben in Termine.txt automatisch "30 Minuten vorher (automatisch)" gesetzt.
- Termintitel und mehrzeilige Terminbeschreibung.
- Bis zu 100 Termine in einer gemeinsamen Termine.txt.
- Bereits mit diesem Tool gespeicherte Termine werden beim nächsten Start wieder geladen.
- Ältere Termine.txt-Dateien ohne Termindauer werden weiterhin gelesen;
  für diese Termine wird die Standarddauer von 5 Minuten eingesetzt.
- Änderungen einzelner Termine aktualisieren nur die betreffende GUI-Zeile,
  statt die komplette Terminübersicht neu aufzubauen.
- Keine Datenbank, kein Cache, kein Index und keine externen Python-Pakete.
- Atomares Speichern reduziert das Risiko einer beschädigten Datei bei einem Abbruch während des Schreibens.

Eingabeformate
--------------
Datum: TT.MM.JJJJ
Uhrzeit: HH:MM
Termindauer: ganze Minuten von 1 bis 10080 (z. B. 5 oder 75)

Tests
-----
Die Testdatei wird in LETZ_FETZ 1.7.3 auf Nutzerwunsch nicht mitgeliefert.
Die Berechnungen und die Ausgabe verwenden weder Cache noch Datenbank noch
persistente Indizes.

Dateien
-------
termin_tool.py          Hauptprogramm
start_termin_tool.bat   Windows-Startdatei
Termine.txt             unveränderte Altdatei / Lese-Fallback; Ausgabe auf Desktop
README.txt              Diese Anleitung
PRUEFBERICHT.txt        Prüfbericht dieser Projektversion
