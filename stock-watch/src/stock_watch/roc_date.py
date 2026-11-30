from datetime import date

# ROC (民國) year 1 is 1911 CE.
_ROC_YEAR_OFFSET = 1911


def parse_roc_date(text: str) -> date:
    """Convert a ROC date such as ``1151130`` (2026-11-30) to a ``date``.

    TPEx and TWSE write the year with two or three digits, so the text is six
    or seven digits long. Raises ``ValueError`` for anything else.
    """
    digits = text.strip()
    if not digits.isdigit() or len(digits) not in (6, 7):
        raise ValueError(f"not a ROC date: {text!r}")
    year, month, day = int(digits[:-4]), int(digits[-4:-2]), int(digits[-2:])
    return date(year + _ROC_YEAR_OFFSET, month, day)
