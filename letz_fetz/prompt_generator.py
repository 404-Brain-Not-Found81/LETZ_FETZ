"""Prompt-Listenverwaltung: JSON-Dateien ohne Datenbank, Cache oder Suchindex."""
from __future__ import annotations

import copy
import json
import os
import re
import unicodedata
from pathlib import Path

DEFAULTS_FILE = Path(__file__).with_name("prompt_generator_defaults.json")
PROMPTS_FILE = Path(__file__).resolve().parents[1] / "prompts.json"


def category_sort_key(name: str) -> str:
    """Umlaute werden bei der alphabetischen Sortierung wie Grundbuchstaben behandelt."""
    value = unicodedata.normalize("NFKD", name.casefold())
    return "".join(c for c in value if not unicodedata.combining(c))


def prompt_identity(prompt: str) -> str:
    """Vergleicht Kurzbefehle ohne Großschreibung, Leerzeichen und Bindestriche."""
    value = prompt.strip()
    if re.fullmatch(r"/[\w& -]+(?: *\+ */[\w& -]+)*", value):
        value = re.sub(r"[\s-]+", "", value.casefold())
        if value == "/overtheshoulder":
            return "/overshoulder"
    return value


def _validate(data: object) -> list[dict]:
    if not isinstance(data, list):
        raise ValueError("Promptdaten müssen eine Kategorienliste sein.")
    names: set[str] = set()
    for category in data:
        if not isinstance(category, dict) or not isinstance(category.get("name"), str) \
                or not category["name"].strip() or not isinstance(category.get("prompts"), list):
            raise ValueError("Ungültige Kategorie in den Promptdaten.")
        normalized = category["name"].strip().casefold()
        if normalized in names:
            raise ValueError("Ein Kategoriename ist mehrfach vorhanden.")
        names.add(normalized)
        for item in category["prompts"]:
            if not isinstance(item, dict) or not isinstance(item.get("prompt"), str) \
                    or not item["prompt"].strip() or not isinstance(item.get("description"), str):
                raise ValueError("Ungültiger Prompt oder Beschreibung in den Promptdaten.")
    return data


class PromptStore:
    """Liest alle Daten beim Öffnen, speichert Änderungen sofort und atomar."""

    def __init__(self, path: Path | None = None, *, defaults_only: bool = False):
        self.path = path if path is not None else PROMPTS_FILE
        source = DEFAULTS_FILE if defaults_only or not self.path.exists() else self.path
        self.categories = _validate(json.loads(source.read_text(encoding="utf-8-sig")))

    def sorted_categories(self) -> list[dict]:
        return sorted(self.categories, key=lambda c: category_sort_key(c["name"]))

    def search(self, query: str) -> list[tuple[str, dict]]:
        """Durchsucht alle aktuellen Prompts direkt, ohne Cache oder Suchindex."""
        needle = query.strip().casefold()
        if not needle:
            return []
        command = prompt_identity(needle) if needle.startswith("/") else None
        return [(category["name"], item)
                for category in self.sorted_categories()
                for item in category["prompts"]
                if needle in item["prompt"].casefold() or needle in item["description"].casefold()
                or (command is not None and command in prompt_identity(item["prompt"]))]

    def _write(self, categories: list[dict]) -> None:
        target = self.path
        temp = target.with_name(target.name + ".tmp")
        try:
            temp.write_text(json.dumps(categories, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            os.replace(temp, target)
        finally:
            if temp.exists():
                temp.unlink()

    def add_category(self, name: str) -> None:
        name = name.strip()
        if not name:
            raise ValueError("Kategorie darf nicht leer sein.")
        if any(cat["name"].casefold() == name.casefold() for cat in self.categories):
            raise ValueError("Diese Kategorie existiert bereits.")
        new_data = copy.deepcopy(self.categories)
        new_data.append({"name": name, "prompts": []})
        self._write(new_data)
        self.categories = new_data

    def add_prompt(self, category_name: str, prompt: str, description: str) -> None:
        if not prompt.strip():
            raise ValueError("Prompt darf nicht leer sein.")
        identity = prompt_identity(prompt)
        if any(prompt_identity(item["prompt"]) == identity
               for category in self.categories for item in category["prompts"]):
            raise ValueError("Dieser Prompt existiert bereits.")
        new_data = copy.deepcopy(self.categories)
        for category in new_data:
            if category["name"] == category_name:
                category["prompts"].append({"prompt": prompt, "description": description})
                self._write(new_data)
                self.categories = new_data
                return
        raise ValueError("Kategorie wurde nicht gefunden.")

    def delete_prompt(self, category_name: str, index: int) -> None:
        new_data = copy.deepcopy(self.categories)
        for category in new_data:
            if category["name"] == category_name:
                if index < 0 or index >= len(category["prompts"]):
                    raise ValueError("Prompt wurde nicht gefunden.")
                del category["prompts"][index]
                self._write(new_data)
                self.categories = new_data
                return
        raise ValueError("Kategorie wurde nicht gefunden.")
