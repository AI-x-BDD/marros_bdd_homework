from decimal import Decimal
from pathlib import Path
from typing import Annotated, Protocol

from fastapi import FastAPI, HTTPException
from fastapi import Path as PathParameter
from fastapi.staticfiles import StaticFiles

from stock_watch.charts.daily_chart import DailyBar, DailyChart, Instrument

# TAIEX or a stock code; anything else never reaches the database.
_CODE = r"^[0-9A-Z]{1,10}$"


class ChartQueries(Protocol):
    def list_instruments(self) -> list[Instrument]: ...

    def find_daily_chart(self, code: str) -> DailyChart | None: ...


def create_app(charts: ChartQueries, *, static_directory: Path | None = None) -> FastAPI:
    """The local website: a JSON API under /api, and the built frontend at / when given one."""
    app = FastAPI(title="stock-watch")

    @app.get("/api/instruments")
    def list_instruments() -> list[dict]:
        return [{"code": i.code, "name": i.name} for i in charts.list_instruments()]

    @app.get("/api/instruments/{code}/daily-bars")
    def daily_bars(code: Annotated[str, PathParameter(pattern=_CODE)]) -> dict:
        chart = charts.find_daily_chart(code)
        if chart is None:
            raise HTTPException(status_code=404, detail=f"沒有 {code} 的資料")
        return {
            "code": chart.instrument.code,
            "name": chart.instrument.name,
            "bars": [_bar(b) for b in chart.bars],
        }

    if static_directory is not None:
        app.mount("/", StaticFiles(directory=static_directory, html=True), name="web")
    return app


def _bar(bar: DailyBar) -> dict:
    return {
        "date": bar.data_date.isoformat(),
        "open": _number(bar.open),
        "high": _number(bar.high),
        "low": _number(bar.low),
        "close": _number(bar.close),
        "volume_lots": bar.volume_lots,
    }


def _number(value: Decimal | None) -> float | None:
    # Prices are stored exactly; the chart only needs them to draw and display.
    return None if value is None else float(value)
