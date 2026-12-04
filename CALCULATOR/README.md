# CALCULATOR

## Projektstand

CALCULATOR ist die umgebaute Version von `Rechner.html` im Design der bereitgestellten Datei `MASSEFFECT_128`.

## Umgesetzte Vorgaben

- Das MASSEFFECT-Design wurde auf `Rechner.html` übertragen.
- Projektname, Seitentitel, Header und Footer wurden auf `CALCULATOR` angepasst.
- Das Favicon aus der Designvorlage wurde übernommen.
- Die Rechnerfunktionen aus `Rechner.html` bleiben erhalten:
  - Addition
  - Subtraktion
  - Multiplikation
  - Division mit Ganzzahl-Quotient und Rest
  - Schritt hinzufügen
  - Alles neu berechnen
  - Alles leeren
  - Ergebnis kopieren
  - automatische Schrittkette von oben nach unten
- Die JavaScript-Funktionen wurden sauber in getrennte Dateien unter `js/functions/` und `js/buttons/` ausgelagert.
- Es wird kein WASM verwendet.

## Projektstruktur

```text
CALCULATOR/
├── Rechner.html
├── README.md
├── assets/
│   ├── fonts/
│   └── icons/
├── css/
│   └── calculator.css
└── js/
    ├── state.js
    ├── init.js
    ├── buttons/
    └── functions/
```

## Start

`Rechner.html` im Browser öffnen.

## Prüfstatus

Vor Bereitstellung geprüft:

- Button-Zuordnung vorhanden
- Rechnerfunktionen getrennt eingebunden
- Syntaxprüfung der JavaScript-Dateien durchgeführt
- HTML-Struktur geprüft
- Tabellen-Rendering ist im aktuellen Projekt nicht betroffen, da keine Tabelle in `Rechner.html` verwendet wird
