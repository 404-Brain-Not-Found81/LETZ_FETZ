"""CSV/TXT-Einleselogik für TABLEVIEWER ohne Cache, Index oder Datenbank."""
from __future__ import annotations

import csv
from collections import Counter
from dataclasses import dataclass
import io
from itertools import chain, islice
from pathlib import Path
import re


@dataclass
class TableData:
    headers: list[str]
    rows: list[list[str]]
    delimiter_name: str


_CANDIDATES = (
    ("Komma", ","), ("Semikolon", ";"), ("Pipe", "|"),
    ("Tab", "\t"), ("Mehrere Leerzeichen", "  "), ("Ein Leerzeichen", " "),
)
_NUMERIC_START = re.compile(r"^[\s]*[+-]?(?:(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?|Infinity)")
_ISO_DATE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _split_line(line: str, delimiter: str) -> list[str]:
    if delimiter in (",", ";"):
        return [cell.strip() for cell in next(csv.reader([line], delimiter=delimiter))]
    if delimiter == "  ":
        return [part.strip() for part in re.split(r"\s{2,}", line)]
    if delimiter == " ":
        return [part.strip() for part in re.split(r" +", line)]
    return [part.strip() for part in line.split(delimiter)]


def detect_delimiter(text: str) -> tuple[str, str]:
    sample = list(islice((m.group() for m in re.finditer(r"[^\r\n\v\f\x1c-\x1e\x85\u2028\u2029]+", text) if m.group().strip()), 50))
    best_name, best_delimiter = _CANDIDATES[0]
    best_score = float("-inf")
    for name, delimiter in _CANDIDATES:
        if not sample:
            score = -1000.0
        else:
            counts = [len(_split_line(line, delimiter)) for line in sample]
            # Gleichstand: wie im Original erhält die größere Spaltenzahl Vorrang.
            frequencies = Counter(counts)
            mode = max(frequencies, key=lambda value: (frequencies[value], value))
            score = frequencies[mode] * 5 + sum(counts) / len(counts)
            if mode == 1:
                score -= 1000
        if score > best_score:
            best_name, best_delimiter, best_score = name, delimiter, score
    return best_name, best_delimiter


def _records(handle, delimiter: str):
    if delimiter in (",", ";"):
        records = csv.reader(handle, delimiter=delimiter)
        for row in records:
            cells = [cell.strip() for cell in row]
            if any(cells):
                yield cells
    else:
        for line in handle:
            if line.strip():
                yield _split_line(line.rstrip("\r\n"), delimiter)


def _build_table(records, name: str) -> TableData:
    iterator = iter(records)
    first = next(iterator, None)
    if first is None:
        return TableData([], [], name)

    def text_only(row: list[str]) -> bool:
        return all(not _NUMERIC_START.match(cell) and not _ISO_DATE.match(cell) for cell in row)

    header_rows = [first]
    first_data = None
    while len(header_rows) < 3:
        candidate = next(iterator, None)
        if candidate is None:
            break
        if len(candidate) != len(first) or not text_only(candidate):
            first_data = candidate
            break
        header_rows.append(candidate)

    width = len(first)

    def shape(row: list[str]) -> list[str]:
        # Vorhandene Zeilen direkt angleichen: keine zweite Kopie aller Zellen.
        if len(row) < width:
            row.extend([""] * (width - len(row)))
        elif len(row) > width:
            del row[width:]
        return row

    head_rows = [shape(row) for row in header_rows]
    headers = [" / ".join(row[column] for row in head_rows).strip() or f"Spalte {column + 1}"
               for column in range(width)]
    repeated_header = "||".join(head_rows[-1])
    data = [shape(row) for row in chain(() if first_data is None else (first_data,), iterator)
            if "||".join(row) != repeated_header]
    return TableData(headers, data, name)


def parse_table(text: str) -> TableData:
    name, delimiter = detect_delimiter(text)
    return _build_table(_records(io.StringIO(text, newline=""), delimiter), name)


def load_table(path: str | Path) -> TableData:
    """Liest die Datei zeilenweise, ohne Komplettkopie der Datei im RAM."""
    with Path(path).open("rb") as binary:
        sample = binary.read(65536)
    try:
        # Ein unvollständiges UTF-8-Zeichen am Sample-Ende soll keinen ANSI-Fallback auslösen.
        import codecs
        codecs.getincrementaldecoder("utf-8-sig")().decode(sample, final=False)
        encoding = "utf-8-sig"
    except UnicodeDecodeError:
        encoding = "cp1252"
    with Path(path).open("r", encoding=encoding, errors="replace", newline="") as handle:
        sampled_lines = []
        while len(sampled_lines) < 50:
            line = handle.readline()
            if not line:
                break
            if line.strip():
                sampled_lines.append(line)
        name, delimiter = detect_delimiter("".join(sampled_lines))
        handle.seek(0)
        return _build_table(_records(handle, delimiter), name)
