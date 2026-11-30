"""F3: local web server: the daily candle page and its JSON API."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import kline, store

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
STATIC = {"/": ("index.html", "text/html; charset=utf-8"), "/kline.js": ("kline.js", "text/javascript")}


def kline_payload(conn, market: str, code: str) -> dict:
    bars = kline.daily_bars(conn, market, code)
    return {
        "market": market,
        "code": code,
        "bars": [
            {"date": b.data_date, "open": b.open, "high": b.high, "low": b.low, "close": b.close,
             "volume_lots": kline.to_lots(b.volume)}
            for b in bars
        ],
    }


def make_handler(conn):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/api/kline":
                q = parse_qs(url.query)
                body = json.dumps(kline_payload(conn, q.get("market", ["tpex"])[0], q.get("code", [""])[0]),
                                  ensure_ascii=False).encode()
                return self._send(200, "application/json; charset=utf-8", body)
            if url.path in STATIC:
                name, ctype = STATIC[url.path]
                return self._send(200, ctype, (WEB_DIR / name).read_bytes())
            self._send(404, "text/plain", b"not found")

        def _send(self, status, ctype, body):
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="stock-watch.db")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(store.connect(args.db)))
    print(f"http://localhost:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
