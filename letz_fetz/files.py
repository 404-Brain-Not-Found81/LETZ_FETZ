"""Dateisystem: Bilder finden, Ausgabenamen planen, sicher schreiben."""
from __future__ import annotations

import os
import re
import shutil
import tempfile

from . import config as C

_NUM = re.compile(r"(\d+)")


def natural_key(name: str) -> list:
    """'bild2' < 'bild10' (natürliche Sortierung)."""
    return [int(t) if t.isdigit() else t.casefold() for t in _NUM.split(name)]


def list_images(folder: str, mode: str) -> tuple[list[str], int]:
    """Alle unterstützten Bilder eines Ordners (nicht rekursiv).

    Rückgabe: (Pfade natürlich sortiert, Anzahl übersprungener Bilddateien,
    die in dieser Betriebsart nicht unterstützt werden).
    """
    allowed = C.supported_extensions(mode)
    files, skipped = [], 0
    with os.scandir(folder) as it:
        for entry in it:
            if not entry.is_file():
                continue
            ext = os.path.splitext(entry.name)[1].lower()
            if ext in allowed:
                files.append(entry.path)
            elif ext in C.CONVERTIBLE_EXT:
                skipped += 1
    files.sort(key=lambda p: natural_key(os.path.basename(p)))
    return files, skipped


def filter_supported(paths: list[str], mode: str) -> tuple[list[str], int]:
    allowed = C.supported_extensions(mode)
    ok = [p for p in paths if os.path.splitext(p)[1].lower() in allowed]
    ok.sort(key=lambda p: natural_key(os.path.basename(p)))
    return ok, len(paths) - len(ok)


def output_dir(folder: str) -> str:
    return os.path.join(folder, C.OUTPUT_DIR_NAME)


def plan_outputs(sources: list[str], out_dir: str, mode: str, target_fmt: str | None) -> list[str]:
    """Kollisionsfreie Zielpfade im Ausgabeordner.

    * Komprimieren: Name und Endung bleiben gleich.
    * Konvertieren/Kombi: neue Endung.
    * Namensgleichheit innerhalb des Auftrags (bild.png + bild.jpg -> bild.webp)
      wird über die Quellendung aufgelöst (bild_png.webp, bild_jpg.webp).
    * Bereits vorhandene Dateien werden NIE überschrieben (Zähler _2, _3, ...).
    Vergleiche erfolgen ohne Groß-/Kleinschreibung (Windows-sicher).
    """
    try:
        existing = {n.casefold() for n in os.listdir(out_dir)}
    except FileNotFoundError:
        existing = set()

    def new_ext(src: str) -> str:
        return os.path.splitext(src)[1] if mode == C.MODE_COMPRESS else "." + str(target_fmt).lower()

    first_pass = [os.path.splitext(os.path.basename(s))[0] + new_ext(s) for s in sources]
    counts: dict[str, int] = {}
    for name in first_pass:
        counts[name.casefold()] = counts.get(name.casefold(), 0) + 1

    used = set(existing)
    result = []
    for src, name in zip(sources, first_pass):
        stem, ext = os.path.splitext(name)
        if counts[name.casefold()] > 1:
            stem = f"{stem}_{os.path.splitext(src)[1].lstrip('.').lower()}"
        candidate, n = stem + ext, 2
        while candidate.casefold() in used:
            candidate = f"{stem}_{n}{ext}"
            n += 1
        used.add(candidate.casefold())
        result.append(os.path.join(out_dir, candidate))
    return result


def write_atomic(path: str, data: bytes) -> None:
    """Schreibt über eine Temporärdatei + Umbenennen: nie halbe Dateien im Ziel."""
    folder = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(prefix=".letzfetz_", suffix=".part", dir=folder)
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def copy_atomic(src: str, path: str) -> None:
    folder = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(prefix=".letzfetz_", suffix=".part", dir=folder)
    os.close(fd)
    try:
        shutil.copy2(src, tmp)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
