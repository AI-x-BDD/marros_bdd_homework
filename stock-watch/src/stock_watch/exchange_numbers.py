import re
from decimal import Decimal

# Plain decimal with an optional sign; rejects exponents, NaN, Infinity and
# thousands separators so a format change fails loudly instead of parsing wrong.
_DECIMAL = re.compile(r"[+-]?\d+(\.\d+)?")
_DIGITS = re.compile(r"\d+")


def parse_decimal_or_none(text: str) -> Decimal | None:
    """Parse an exchange price or change exactly; dashes (``---``) mean no value."""
    value = text.strip()
    if value and set(value) == {"-"}:
        return None
    if not _DECIMAL.fullmatch(value):
        raise ValueError(f"not a decimal: {text!r}")
    return Decimal(value)


def parse_count(text: str) -> int:
    """Parse a non-negative whole number such as shares or a transaction count."""
    value = text.strip()
    if not _DIGITS.fullmatch(value):
        raise ValueError(f"not a whole number: {text!r}")
    return int(value)
