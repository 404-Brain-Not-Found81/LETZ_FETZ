"""Exakte Ganzzahl-Arithmetik für den integrierten CALCULATOR.

Keine Zwischenergebnisse werden zwischengespeichert. Die Dezimalumwandlung
unterstützt auch Eingaben oberhalb von Pythons standardmäßigem 4300-Ziffern-Limit.
"""
from __future__ import annotations

import re
import sys


_DECIMAL = re.compile(r"[+-]?[0-9]+\Z")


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
    # Divide-and-conquer avoids multiplying an ever-growing integer once per
    # nine digits. Built-in conversions remain below the interpreter limit.
    leaf = min(limit, 1000)
    def combine(part: str) -> int:
        if len(part) <= leaf:
            return int(part)
        mid = len(part) // 2
        return combine(part[:mid]) * 10 ** (len(part) - mid) + combine(part[mid:])
    return sign * combine(digits)


def decimal_string(value: int) -> str:
    limit = getattr(sys, "get_int_max_str_digits", lambda: 0)()
    if not limit or value.bit_length() * 30103 // 100000 + 1 < limit:
        return str(value)
    if not value:
        return "0"
    sign = "-" if value < 0 else ""
    leaf = min(limit, 1000)
    def convert(number: int) -> str:
        digits_upper = number.bit_length() * 30103 // 100000 + 1
        if digits_upper <= leaf:
            return str(number)
        mid = digits_upper // 2
        upper, lower = divmod(number, 10 ** mid)
        if not upper:
            return convert(lower)
        return convert(upper) + convert(lower).zfill(mid)
    return sign + convert(abs(value))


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
        quotient, remainder = divmod(abs(left), abs(right))
        if (left < 0) != (right < 0):
            quotient = -quotient
        if left < 0:
            remainder = -remainder
        # divmod guarantees q*b + r == left after the sign adjustments.
        return (f"QUOTIENT: {decimal_string(quotient)}\n"
                f"REST:     {decimal_string(remainder)}\n\n"
                f"CHECK: q*b + r = {decimal_string(left)}", quotient)
    else:
        raise ValueError("Unbekannte Rechnungsart.")
    return decimal_string(result), result
