from stock_watch.open_api_client import DEFAULT_MAX_BYTES, DEFAULT_TIMEOUT_SECONDS, OpenApiClient

DEFAULT_URL = "https://openapi.twse.com.tw/v1/indicesReport/MI_5MINS_HIST"


class TwseIndexClient(OpenApiClient):
    """Fetches this month's daily TAIEX bars from the TWSE OpenAPI."""

    def __init__(
        self,
        url: str = DEFAULT_URL,
        *,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_bytes: int = DEFAULT_MAX_BYTES,
    ):
        super().__init__(
            url,
            source_name="indicesReport/MI_5MINS_HIST",
            provider="證交所",
            timeout_seconds=timeout_seconds,
            max_bytes=max_bytes,
        )
