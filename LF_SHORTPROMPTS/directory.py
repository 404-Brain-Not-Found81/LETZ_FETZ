"""Direkte Suche und Dateioperationen für die native Kurzprompt-Oberfläche.

Die Fachregeln und atomare Speicherung des Originalprojekts bleiben maßgeblich.
Keine Suchindizes, Ergebnis-Caches oder Datenbanken.
"""
from . import server


def load():
    with server.LOCK:
        data = server.load_data()
    return _validate(data)


def _validate(data):
    if not isinstance(data, list):
        raise ValueError("Die Projektdatei muss eine Kategorienliste enthalten.")
    for group in data:
        if (not isinstance(group, dict) or not isinstance(group.get("name"), str)
                or not isinstance(group.get("prompts"), list)):
            raise ValueError("Ungültige Kategorie in der Projektdatei.")
        for entry in group["prompts"]:
            if (not isinstance(entry, dict) or not isinstance(entry.get("prompt"), str)
                    or not isinstance(entry.get("description"), str)):
                raise ValueError("Ungültiger Kurzprompt in der Projektdatei.")
    return data


def search(data, query):
    """Alle Wörter müssen in Kategorie, Kurzprompt oder Beschreibung vorkommen."""
    words = query.lower().split()
    result = []
    for group in data:
        name = group["name"].lower()
        entries = group["prompts"]
        if words and not all(word in name for word in words):
            entries = [entry for entry in entries if _matches(name, entry, words)]
        if entries or (not group["prompts"] and all(word in name for word in words)):
            result.append((group["name"], entries))
    return result


def _matches(name, entry, words):
    text = f'{name} {entry["prompt"]} {entry["description"]}'.lower()
    return all(word in text for word in words)


def commit(payload):
    """Vor jeder Änderung Originaldatei neu lesen; atomar schreiben."""
    with server.LOCK:
        data = _validate(server.load_data())
        server.change(data, payload)
        server.save_data(data)
    return data
