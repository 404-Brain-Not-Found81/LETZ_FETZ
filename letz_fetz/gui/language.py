"""Application language, explicit UI translations and atomic preference storage."""
from pathlib import Path
import json
import os

SETTINGS = Path(__file__).resolve().parents[2] / "sprache.json"


def load_language():
    try:
        value = json.loads(SETTINGS.read_text(encoding="utf-8"))["language"]
        return value if value in ("de", "en") else "de"
    except (OSError, ValueError, KeyError, TypeError):
        return "de"


_LANGUAGE = load_language()
EN = json.loads(Path(__file__).with_name("en.json").read_text(encoding="utf-8"))


def language():
    return _LANGUAGE


def save_language(code):
    if code not in ("de", "en"):
        raise ValueError("Invalid language")
    temp = SETTINGS.with_suffix(".tmp")
    temp.write_text(json.dumps({"language": code}) + "\n", encoding="utf-8")
    os.replace(temp, SETTINGS)


def tr(text):
    return EN.get(text, text) if _LANGUAGE == "en" else text
