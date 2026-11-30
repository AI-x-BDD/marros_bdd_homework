import pytest

# A row as TPEx returned it for 5483 on 2026-11-30; tests override fields.
_BASE_ROW = {
    "Date": "1151130",
    "SecuritiesCompanyCode": "5483",
    "CompanyName": "中美晶",
    "Close": "149.00",
    "Change": "+7.50",
    "Open": "145.50",
    "High": "151.00",
    "Low": "143.50",
    "Average": "148.04",
    "TradingShares": "8976718",
    "TransactionAmount": "1328896176",
    "TransactionNumber": "8392",
    "LatestBidPrice": "149.00",
    "LatesAskPrice": "150.00",
    "Capitals": "641221651",
    "NextReferencePrice": "149.00",
    "NextLimitUp": "163.50",
    "NextLimitDown": "134.50",
}


@pytest.fixture
def tpex_row():
    """Build a TPEx daily-quote row; keyword arguments replace fields."""

    def build(**fields: str) -> dict[str, str]:
        return {**_BASE_ROW, **fields}

    return build
