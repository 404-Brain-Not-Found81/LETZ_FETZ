"""Auflösung der Ansicht: Auswahl, Skalierungsrechnung und gespeicherte Einstellung.

Bewusst ohne Qt-Import: die Skalierung muss vor dem Erzeugen der QApplication
über Umgebungsvariablen gesetzt werden (Qt liest sie nur beim Start).

Mathematik: Das Layout ist für die Basisgröße B = 1240 × 820 logische Pixel entworfen.
Für eine gewählte Auflösung W × H gilt der Skalierungsfaktor

    s = min(W / 1240, H / 820)

Damit passt die Basis-Gestaltung vollständig in W × H, und das Hauptfenster erhält
die logische Größe (W / s) × (H / s) – also genau W × H physische Pixel. Die
Betriebssystem-Skalierung wird dafür abgeschaltet, sodass s allein gilt.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

BASE_WIDTH = 1240
BASE_HEIGHT = 820

RESOLUTIONS: tuple[tuple[int, int], ...] = (
    (1024, 768), (1280, 720), (1280, 800), (1366, 768), (1440, 900), (1600, 900),
    (1680, 1050), (1920, 1080), (1920, 1200), (2560, 1440), (2560, 1600), (3840, 2160),
)

SETTINGS_FILE = Path(__file__).resolve().parents[1] / "einstellungen.json"
_KEY = "aufloesung"
_ENV_KEYS = ("QT_SCALE_FACTOR", "QT_ENABLE_HIGHDPI_SCALING")
_ORIGINAL_ENV: dict[str, str | None] = {key: os.environ.get(key) for key in _ENV_KEYS}


def label(resolution: tuple[int, int] | None) -> str:
    return "STANDARD (SYSTEM)" if resolution is None else f"{resolution[0]} × {resolution[1]}"


def scale_for(resolution: tuple[int, int]) -> float:
    width, height = resolution
    return min(width / BASE_WIDTH, height / BASE_HEIGHT)


def logical_size(resolution: tuple[int, int]) -> tuple[int, int]:
    """Logische Fenstergröße, die bei Faktor s genau die gewählten physischen Pixel ergibt."""
    s = scale_for(resolution)
    return round(resolution[0] / s), round(resolution[1] / s)


def load_resolution(path: Path | None = None) -> tuple[int, int] | None:
    """Gespeicherte Auswahl lesen; fehlende oder ungültige Datei bedeutet STANDARD."""
    try:
        value = json.loads((path or SETTINGS_FILE).read_text(encoding="utf-8")).get(_KEY)
        width, height = (int(part) for part in str(value).lower().split("x"))
    except (OSError, ValueError, AttributeError, TypeError):
        return None
    return (width, height) if (width, height) in RESOLUTIONS else None


def save_resolution(resolution: tuple[int, int] | None, path: Path | None = None) -> None:
    """Atomar speichern (Temporärdatei + Umbenennen); OSError wird an den Aufrufer gemeldet."""
    target = path or SETTINGS_FILE
    value = "standard" if resolution is None else f"{resolution[0]}x{resolution[1]}"
    temp = target.with_name(target.name + ".tmp")
    temp.write_text(json.dumps({_KEY: value}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, target)


def apply_environment(resolution: tuple[int, int] | None) -> None:
    """Vor QApplication aufrufen: setzt die Qt-Skalierung für alle Fenster des Prozesses."""
    if resolution is None:
        for key in _ENV_KEYS:                       # ursprünglichen Zustand wiederherstellen
            if _ORIGINAL_ENV[key] is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = _ORIGINAL_ENV[key]
        return
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"
    os.environ["QT_SCALE_FACTOR"] = f"{scale_for(resolution):.6f}"


def original_environment() -> dict[str, str | None]:
    """Umgebung vor der Änderung – für einen sauberen Neustart."""
    return dict(_ORIGINAL_ENV)
