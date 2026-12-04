"""Exakte Ganzzahl-Arithmetik für den integrierten CALCULATOR.

Keine Zwischenergebnisse werden zwischengespeichert. Die Dezimalumwandlung
unterstützt auch Eingaben oberhalb von Pythons standardmäßigem 4300-Ziffern-Limit.
"""
from __future__ import annotations

import re
import sys


_DECIMAL = re.compile(r"[+-]?[0-9]+\Z")
_BASE = 1_000_000_000


def parse_decimal(value: str) -> int:
    normalized = "".join(value.split())
    if not normalized:
        raise ValueError("Eingabe ist leer.")
    if not _DECIMAL.fullmatch(normalized):
        raise ValueError("Ungültige Zahl. Erlaubt: optional +/-, dann nur Ziffern (0-9).")

    limit = getattr(sys, "get_int_max_str_digits", lambda: 0)()
    if not limit or len(normalized.lstrip("+-")) <= limit:
        return int(normalized)

    sign = -1 if normalized[0] == "-" else 1
    digits = normalized.lstrip("+-")
    first = len(digits) % 9 or 9
    number = int(digits[:first])
    for offset in range(first, len(digits), 9):
        number = number * _BASE + int(digits[offset:offset + 9])
    return sign * number


def decimal_string(value: int) -> str:
    limit = getattr(sys, "get_int_max_str_digits", lambda: 0)()
    if not limit or value.bit_length() * 30103 // 100000 + 1 < limit:
        return str(value)
    if not value:
        return "0"
    sign = "-" if value < 0 else ""
    unsigned = abs(value)
    parts = []
    while unsigned:
        unsigned, chunk = divmod(unsigned, _BASE)
        parts.append(chunk)
    return sign + str(parts[-1]) + "".join(f"{n:09d}" for n in reversed(parts[:-1]))


def calculate(operator: str, left: int, right: int) -> tuple[str, int]:
    """Liefert Anzeigetext und den exakten Zwischenwert für den Folgeschritt."""
    if operator == "add":
        result = left + right
    elif operator == "sub":
        result = left - right
    elif operator == "mul":
        result = left * right
    elif operator == "div":
        if not right:
            raise ValueError("Division durch 0 ist nicht erlaubt.")
        # Wie JavaScript BigInt: Quotient in Richtung Null, Rest mit Dividendenvorzeichen.
        quotient = abs(left) // abs(right)
        if (left < 0) != (right < 0):
            quotient = -quotient
        remainder = left - quotient * right
        return (f"QUOTIENT: {decimal_string(quotient)}\n"
                f"REST:     {decimal_string(remainder)}\n\n"
                f"CHECK: q*b + r = {decimal_string(quotient * right + remainder)}", quotient)
    else:
        raise ValueError("Unbekannte Rechnungsart.")
    return decimal_string(result), result
