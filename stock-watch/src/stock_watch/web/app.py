from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Annotated, Protocol

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi import Path as PathParameter
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles

from stock_watch.charts.daily_chart import DailyBar, DailyChart, Instrument
from stock_watch.charts.instrument_search import search_instruments
from stock_watch.indicators.daily_indicators import daily_indicators
from stock_watch.watchlist.watchlist_item import WatchlistItem

# TAIEX or a stock code; anything else never reaches the database.
_CODE = r"^[0-9A-Z]{1,10}$"
# Indicators are shown to two decimals, rounded half up as quote screens do.
_DISPLAY_STEP = Decimal("0.01")
# Only requests addressed to this machine: a page on another site that
# resolves its own name to 127.0.0.1 (DNS rebinding) is turned away.
LOCAL_HOSTS = ("127.0.0.1", "localhost")
Code = Annotated[str, PathParameter(pattern=_CODE)]
# Longer than any code or name; caps the work one keystroke can ask for.
SearchQuery = Annotated[str, Query(max_length=50)]


class ChartQueries(Protocol):
    def list_instruments(self) -> list[Instrument]: ...

    def find_daily_chart(self, code: str) -> DailyChart | None: ...


class Watchlist(Protocol):
    def add(self, code: str) -> bool: ...

    def remove(self, code: str) -> None: ...

    def items(self) -> list[WatchlistItem]: ...


def create_app(
    charts: ChartQueries,
    *,
    watchlist: Watchlist | None = None,
    static_directory: Path | None = None,
) -> FastAPI:
    """The local website: a JSON API under /api, and the built frontend at / when given one."""
    app = FastAPI(title="stock-watch")
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=list(LOCAL_HOSTS))

    @app.get("/api/instruments")
    def list_instruments() -> list[dict]:
        return [{"code": i.code, "name": i.name} for i in charts.list_instruments()]

    @app.get("/api/search")
    def search(q: SearchQuery = "") -> dict:
        result = search_instruments(charts.list_instruments(), q)
        return {"items": [{"code": i.code, "name": i.name} for i in result.instruments], "total": result.total}

    @app.get("/api/instruments/{code}/daily-bars")
    def daily_bars(code: Code) -> dict:
        chart = charts.find_daily_chart(code)
        if chart is None:
            raise HTTPException(status_code=404, detail=f"沒有 {code} 的資料")
        return {
            "code": chart.instrument.code,
            "name": chart.instrument.name,
            "bars": [_bar(b, i) for b, i in zip(chart.bars, daily_indicators(chart.bars), strict=True)],
        }

    if watchlist is not None:
        _add_watchlist_routes(app, watchlist)
    if static_directory is not None:
        app.mount("/", StaticFiles(directory=static_directory, html=True), name="web")
    return app


def _add_watchlist_routes(app: FastAPI, watchlist: Watchlist) -> None:
    # PUT and DELETE rather than POST: a cross-site page cannot send them
    # without a CORS preflight, which this API never grants.
    @app.get("/api/watchlist")
    def list_watchlist() -> list[dict]:
        return [_watchlist_item(item) for item in watchlist.items()]

    @app.put("/api/watchlist/{code}", status_code=204)
    def add_to_watchlist(code: Code) -> Response:
        if not watchlist.add(code):
            raise HTTPException(status_code=404, detail=f"沒有 {code} 的資料")
        return Response(status_code=204)

    @app.delete("/api/watchlist/{code}", status_code=204)
    def remove_from_watchlist(code: Code) -> Response:
        watchlist.remove(code)
        return Response(status_code=204)


def _watchlist_item(item: WatchlistItem) -> dict:
    return {
        "code": item.code,
        "name": item.name,
        "date": item.data_date.isoformat(),
        "close": _number(item.close),
        "change": _number(item.change),
        "change_percent": _number(_rounded(item.change_percent)),
    }


def _rounded(value: Decimal | None) -> Decimal | None:
    return None if value is None else value.quantize(_DISPLAY_STEP, ROUND_HALF_UP)


def _bar(bar: DailyBar, indicators: dict[str, Decimal | None]) -> dict:
    return {
        "date": bar.data_date.isoformat(),
        "open": _number(bar.open),
        "high": _number(bar.high),
        "low": _number(bar.low),
        "close": _number(bar.close),
        "volume_lots": bar.volume_lots,
        "indicators": {name: _number(_rounded(value)) for name, value in indicators.items()},
    }


def _number(value: Decimal | None) -> float | None:
    # Prices are stored exactly; the chart only needs them to draw and display.
    return None if value is None else float(value)
