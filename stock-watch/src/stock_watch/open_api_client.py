import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

DEFAULT_TIMEOUT_SECONDS = 30.0
# TPEx's full quote list is about 5 MB; the cap only guards against a runaway body.
DEFAULT_MAX_BYTES = 50 * 1024 * 1024


@dataclass(frozen=True)
class FetchedResponse:
    payload: Any
    last_modified: str | None


class FetchError(Exception):
    """Fetching failed; ``transient`` says whether trying again may help."""

    def __init__(self, reason: str, *, transient: bool):
        super().__init__(reason)
        self.transient = transient


class OpenApiClient:
    """Fetches one JSON endpoint of an exchange OpenAPI (no parameters, latest data only).

    ``provider`` names the exchange in the failure reasons the user reads, e.g. 櫃買.
    """

    def __init__(
        self,
        url: str,
        *,
        source_name: str,
        provider: str,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_bytes: int = DEFAULT_MAX_BYTES,
    ):
        self.source_name = source_name
        self._url = url
        self._provider = provider
        self._timeout_seconds = timeout_seconds
        self._max_bytes = max_bytes

    def fetch(self) -> FetchedResponse:
        request = urllib.request.Request(
            self._url,
            headers={"Accept": "application/json", "User-Agent": "stock-watch/0.1"},
        )
        try:
            # The timeout bounds the connect and every socket read.
            with urllib.request.urlopen(request, timeout=self._timeout_seconds) as response:
                body = response.read(self._max_bytes + 1)
                last_modified = response.headers.get("Last-Modified")
        except urllib.error.HTTPError as error:
            # 5xx and 429 can clear up on their own; other 4xx will not.
            transient = error.code >= 500 or error.code == 429
            raise FetchError(f"{self._provider}回應 HTTP {error.code}", transient=transient) from None
        except TimeoutError:
            raise self._timed_out() from None
        except urllib.error.URLError as error:
            if isinstance(error.reason, TimeoutError):
                raise self._timed_out() from None
            raise FetchError(f"連不上{self._provider}：{error.reason}", transient=True) from None

        if len(body) > self._max_bytes:
            raise FetchError(f"{self._provider}的回應超過 {self._max_bytes:,} bytes", transient=False)
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise FetchError(f"{self._provider}回的不是 JSON", transient=False) from None
        return FetchedResponse(payload=payload, last_modified=last_modified)

    def _timed_out(self) -> FetchError:
        return FetchError(f"{self._provider} {self._timeout_seconds:g} 秒內沒有回應", transient=True)
