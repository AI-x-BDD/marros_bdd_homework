"""Find instruments from what someone types into the search bar (F10, features/F10-搜尋商品.feature)."""

import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass

from stock_watch.charts.daily_chart import Instrument
from stock_watch.twse.index_parser import TAIEX

# A single digit can match ten thousand warrants; past this many the list stops being readable.
SEARCH_LIMIT = 50


@dataclass(frozen=True)
class SearchResult:
    """The first matches to show, and how many matched in all."""

    instruments: tuple[Instrument, ...]
    total: int


def normalize(text: str) -> str:
    """Bring a query and a name to one spelling.

    NFKC turns the full-width digits a Chinese input method types into ASCII,
    casefold ignores letter case, and 臺 reads as 台, which names use both ways.
    """
    return unicodedata.normalize("NFKC", text).strip().casefold().replace("臺", "台")


def search_instruments(
    instruments: Iterable[Instrument], query: str, limit: int = SEARCH_LIMIT
) -> SearchResult:
    """Digits match the start of a code; anything else also matches anywhere in the name.

    TAIEX comes first, then codes in order.
    """
    wanted = normalize(query)
    if not wanted:
        return SearchResult((), 0)
    codes_only = wanted.isdecimal()
    matches = sorted(
        (
            i
            for i in instruments
            if normalize(i.code).startswith(wanted) or (not codes_only and wanted in normalize(i.name))
        ),
        key=lambda i: (i.code != TAIEX, i.code),
    )
    return SearchResult(tuple(matches[:limit]), len(matches))
