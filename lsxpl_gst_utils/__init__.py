"""Dependency-free utilities for Indian GST invoicing.

This package intentionally does *format* validation of GSTINs only; it does
not verify registration status or the GSTIN check digit against any
government service. Always confirm tax treatment with a qualified advisor.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Union

__version__ = "0.1.0"
__all__ = [
    "GstBreakup",
    "GstinParts",
    "amount_in_words_inr",
    "format_inr",
    "is_valid_gstin",
    "parse_gstin",
    "split_gst",
]

Money = Union[int, float, str, Decimal]
_PAISE = Decimal("0.01")
STATE_CODES = {f"{i:02d}" for i in range(1, 39)}

_GSTIN_RE = re.compile(
    r"^(?P<state>[0-9]{2})"
    r"(?P<pan>[A-Z]{5}[0-9]{4}[A-Z])"
    r"(?P<entity>[1-9A-Z])"
    r"(?P<default>Z)"
    r"(?P<check>[0-9A-Z])$"
)


@dataclass(frozen=True)
class GstinParts:
    state_code: str
    pan: str
    entity_code: str
    check_character: str


@dataclass(frozen=True)
class GstBreakup:
    taxable_value: Decimal
    cgst: Decimal
    sgst: Decimal
    igst: Decimal
    total_tax: Decimal
    invoice_total: Decimal


def _money(value: Money) -> Decimal:
    return Decimal(str(value)).quantize(_PAISE, rounding=ROUND_HALF_UP)


def parse_gstin(gstin: str) -> GstinParts:
    """Parse a GSTIN, raising ValueError if its format is invalid."""
    if not isinstance(gstin, str):
        raise ValueError("GSTIN must be a string")
    match = _GSTIN_RE.match(gstin.strip().upper())
    if not match or match.group("state") not in STATE_CODES:
        raise ValueError(f"Invalid GSTIN format: {gstin!r}")
    return GstinParts(
        state_code=match.group("state"),
        pan=match.group("pan"),
        entity_code=match.group("entity"),
        check_character=match.group("check"),
    )


def is_valid_gstin(gstin: str) -> bool:
    """Return True when *gstin* has a valid GSTIN format and state code."""
    try:
        parse_gstin(gstin)
    except ValueError:
        return False
    return True


def split_gst(taxable_value: Money, rate_percent: Money, *, intra_state: bool) -> GstBreakup:
    """Split GST on *taxable_value* at *rate_percent* (for example, 18).

    Intra-state supplies are split into CGST + SGST; inter-state supplies
    are charged as IGST. Amounts are rounded to paise with ROUND_HALF_UP,
    and CGST + SGST always equals the total tax exactly.
    """
    taxable = _money(taxable_value)
    rate = Decimal(str(rate_percent))
    if taxable < 0:
        raise ValueError("taxable_value must not be negative")
    if rate < 0 or rate > 100:
        raise ValueError("rate_percent must be between 0 and 100")
    total_tax = _money(taxable * rate / Decimal("100"))
    if intra_state:
        cgst = _money(total_tax / Decimal("2"))
        sgst = total_tax - cgst
        igst = Decimal("0.00")
    else:
        cgst = sgst = Decimal("0.00")
        igst = total_tax
    return GstBreakup(
        taxable_value=taxable,
        cgst=cgst,
        sgst=sgst,
        igst=igst,
        total_tax=total_tax,
        invoice_total=taxable + total_tax,
    )


_ONES = [
    "Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven",
    "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen",
    "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen",
]
_TENS = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]


def _below_hundred(number: int) -> str:
    if number < 20:
        return _ONES[number]
    tens, ones = divmod(number, 10)
    return _TENS[tens] + (f" {_ONES[ones]}" if ones else "")


def _below_thousand(number: int) -> str:
    hundreds, rest = divmod(number, 100)
    parts = []
    if hundreds:
        parts.append(f"{_ONES[hundreds]} Hundred")
    if rest:
        parts.append(_below_hundred(rest))
    return " ".join(parts)


def _indian_words(number: int) -> str:
    if number == 0:
        return "Zero"
    parts = []
    for value, label in ((10_000_000, "Crore"), (100_000, "Lakh"), (1_000, "Thousand")):
        quotient, number = divmod(number, value)
        if quotient:
            prefix = _indian_words(quotient) if label == "Crore" else _below_hundred(quotient)
            parts.append(f"{prefix} {label}")
    if number:
        parts.append(_below_thousand(number))
    return " ".join(parts)


def amount_in_words_inr(amount: Money) -> str:
    """Return an invoice-style amount in words using the Indian system."""
    value = _money(amount)
    if value < 0:
        raise ValueError("amount must not be negative")
    rupees = int(value)
    paise = int((value - rupees) * 100)
    words = f"{_indian_words(rupees)} Rupees"
    if paise:
        words += f" and {_below_hundred(paise)} Paise"
    return words + " Only"


def format_inr(amount: Money) -> str:
    """Format *amount* with Indian digit grouping, e.g. 1,23,456.50."""
    value = _money(amount)
    sign = "-" if value < 0 else ""
    rupees, paise = divmod(int(abs(value) * 100), 100)
    digits = str(rupees)
    if len(digits) > 3:
        head, tail = digits[:-3], digits[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        groups.insert(0, head)
        digits = ",".join(groups + [tail])
    return f"{sign}{digits}.{paise:02d}"
