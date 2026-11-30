from stock_watch.open_api_client import DEFAULT_MAX_BYTES, DEFAULT_TIMEOUT_SECONDS, OpenApiClient

DEFAULT_URL = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes"


class TpexQuoteClient(OpenApiClient):
    """Fetches the latest day of OTC stock quotes from the TPEx OpenAPI."""

    def __init__(
        self,
        url: str = DEFAULT_URL,
        *,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_bytes: int = DEFAULT_MAX_BYTES,
    ):
        super().__init__(
            url,
            source_name="tpex_mainboard_daily_close_quotes",
            provider="櫃買",
            timeout_seconds=timeout_seconds,
            max_bytes=max_bytes,
        )
