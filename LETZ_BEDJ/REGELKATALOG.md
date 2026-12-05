# Verbindlicher Regelkatalog – L.E.T.Z.BEDJ

1. Alle Buttons werden eckig dargestellt (kein abgerundeter Radius).
2. Alle Buttons erhalten animierte Zustandsübergänge für Hover, Fokus und Betätigung. Deaktivierte Buttons bleiben nicht bedienbar; bei aktivierter Betriebssystemoption für reduzierte Bewegung werden die Übergänge entsprechend reduziert.
3. Jeder Button besitzt ein passendes Symbol und eine Beschriftung, sofern der Nutzer nicht ausdrücklich eine Ausnahme vorgibt.
4. Berechnungen erfolgen ohne Berechnungscache, Index oder Datenbank. Die aktuell dargestellten Waveformwerte und der aktuelle Wiedergabestand sind flüchtige Zustände der Oberfläche, keine wiederverwendbaren Berechnungsarchive.
5. Logische CPU-Threads werden automatisch erkannt; der Rechenpool hat CPU-Threads minus eins, mindestens einen Worker bei einem Ein-Thread-System. Die Backend-I/O-Threads und browserinternen Decoder sind davon getrennt.
6. Medien bleiben am Originalspeicherort. Nur Pfade werden importiert; keine Medienkopien, keine konvertierten Dateien auf der Festplatte.
7. Die Entwicklung erfolgt schrittweise, ausschließlich im beauftragten Umfang. Vor Änderungen den maßgeblichen Projektstand prüfen; nach Änderungen die betroffenen Funktionen und Abhängigkeiten prüfen.
8. Relevante Flaschenhälse im beauftragten Bereich identifizieren und gezielt beheben. Bei jeder Aufgabe geeignete Internetquellen zur technischen Umsetzung recherchieren.
9. Buttons und gegebenenfalls vorhandene Accordions bei betroffenen Änderungen aktualisieren.
10. Keine Testdateien, Testmedien, Vorversionen oder unnötigen Archive dauerhaft aufbewahren. Vor vollständigen Downloads die README aktualisieren, Version festlegen und das Archiv auf Vollständigkeit prüfen.

11. Das gesamte Projekt ist verbindlich responsiv zu gestalten. Header, Menüs, Buttons, Accordions (sofern vorhanden), Decks, Videoansichten, Waveformen, Tabellen und weitere Oberflächenelemente müssen sich an unterschiedliche Bildschirmauflösungen, Browserfenstergrößen und Ausrichtungen anpassen. Neue und geänderte Oberflächen werden auf repräsentativen kleinen und großen Viewports geprüft; horizontale Seitenüberläufe und abgeschnittene Bedienelemente sind zu vermeiden.
12. Es wird keine virtuelle Python-Umgebung (venv) erstellt oder verwendet. Benötigte Python-Bibliotheken werden bei Bedarf direkt in die installierte System-Python-Umgebung installiert. Fehlende Berechtigungen oder Installationsfehler sind transparent zu melden.

13. Wenn von Liedern, Titeln oder Songs gesprochen wird, sind immer beide Medienformate MP3 und MP4 gemeint. Import, Playlist, Deck-Zuweisung, Wiedergabe und alle entsprechenden Funktionen müssen beide Formate berücksichtigen.
