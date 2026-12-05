"""Zentrale Konstanten von LETZ_FETZ."""
from __future__ import annotations

import os

APP_NAME = "LETZ_FETZ"
APP_TITLE = "LETZ_FETZ · Bildwerkstatt"
VERSION = "1.13.0"
# Set mode identifiers here when a new tool is introduced in a release.
NEW_MODES = frozenset()
BEDJ_BADGE = "BETA_V0.7.1"
OUTPUT_DIR_NAME = "LETZ_FETZ_DONE"

# --- Betriebsarten -----------------------------------------------------------
MODE_COMPRESS = "compress"
MODE_CONVERT = "convert"
MODE_BOTH = "both"
MODE_TERMIN = "termin"
MODE_MASSEFFECT_CALC = "masseffect_calc"
MODE_MASSEFFECT_TABLE = "masseffect_table"
MODE_SHORTPROMPTS = "shortprompts"
MODE_BOOKMARK = "bookmark"
MODE_MP4 = "mp4"
MODE_BEDJ = "bedj"

COMPRESSION_LEVELS = (20, 50, 80)            # Ziel-Reduktion der Dateigröße in %
TARGET_FORMATS = ("png", "webp", "jpeg", "jpg", "ico")
ICO_SIZES = ((16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256))
ICO_MIN_SIZE = 1024
ICO_SOURCE_HINT = "ICO: PNG mit transparentem Hintergrund, mindestens 1024 × 1024 px erforderlich."

# --- Qualitätsschutz ---------------------------------------------------------
# Gewichtete SSIM (Y:Cb:Cr = 6:1:1, 8x8-Fenster). Ab 0,98 gilt ein Bild in der
# Bildverarbeitung als visuell nicht unterscheidbar vom Ausgangsbild.
SSIM_GUARD = 0.98

JPEG_Q_MAX = 95          # darüber wächst die Datei ohne sichtbaren Gewinn
JPEG_Q_MIN = 30          # untere Suchgrenze (der Qualitätsschutz greift meist früher)
JPEG_Q_444 = 90          # ab dieser Qualität volle Farbauflösung (4:4:4)
WEBP_Q_MAX = 95
WEBP_Q_MIN = 30
WEBP_METHOD = 4          # libwebp-Aufwand: bestes Verhältnis Tempo/Größe
WEBP_LOSSLESS_EFFORT = 80
PNG_LEVEL_TRUECOLOR = 7  # zlib-Stufe für RGB/RGBA (Stufe 9: ~3x langsamer für nur ~1-4 % Gewinn)
PNG_LEVEL_PALETTE = 9    # Palette/Graustufen: Stufe 9 kostet hier kaum Zeit
PNG_PALETTE_STEPS = (256, 128, 64)
CONVERT_JPEG_Q = 95      # reine Konvertierung: maximale Bildtreue
CONVERT_WEBP_Q = 95

# --- Dateitypen --------------------------------------------------------------
EXT_JPEG = (".jpg", ".jpeg", ".jpe", ".jfif")
EXT_PNG = (".png",)
EXT_WEBP = (".webp",)
EXT_OTHER = (".bmp", ".tif", ".tiff", ".gif")
COMPRESSIBLE_EXT = EXT_JPEG + EXT_PNG + EXT_WEBP
CONVERTIBLE_EXT = COMPRESSIBLE_EXT + EXT_OTHER

MAX_IMAGE_PIXELS = 600_000_000   # Schutz vor defekten/übergroßen Dateien

THUMB_SIZE = 132


def supported_extensions(mode: str) -> tuple[str, ...]:
    """Eingangsformate je Betriebsart."""
    return COMPRESSIBLE_EXT if mode == MODE_COMPRESS else CONVERTIBLE_EXT


def detect_threads() -> tuple[int, int]:
    """(logische Threads des Systems, genutzte Worker = Threads - 1, mind. 1)."""
    counter = getattr(os, "process_cpu_count", None)      # Python >= 3.13 (beachtet Affinität)
    threads = counter() if counter else None
    if not threads:
        try:
            threads = len(os.sched_getaffinity(0))          # Linux
        except (AttributeError, OSError):
            threads = os.cpu_count()
    threads = max(1, int(threads or 1))
    return threads, max(1, threads - 1)
