import json
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from stock_watch.open_api_client import FetchError
from stock_watch.tpex.quote_client import TpexQuoteClient


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 - http.server naming
        route = self.server.routes[self.path]
        route(self)

    def log_message(self, *args):
        pass


def _json(body, last_modified=None):
    def respond(handler):
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        if last_modified:
            handler.send_header("Last-Modified", last_modified)
        handler.send_header("Content-Length", str(len(payload)))
        handler.end_headers()
        handler.wfile.write(payload)

    return respond


def _status(code):
    def respond(handler):
        handler.send_response(code)
        handler.send_header("Content-Length", "0")
        handler.end_headers()

    return respond


def _slow(handler):
    time.sleep(1.0)
    _status(200)(handler)


def _text(body):
    def respond(handler):
        payload = body.encode("utf-8")
        handler.send_response(200)
        handler.send_header("Content-Length", str(len(payload)))
        handler.end_headers()
        handler.wfile.write(payload)

    return respond


@pytest.fixture
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    httpd.routes = {}
    thread = threading.Thread(target=httpd.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
    thread.start()
    yield httpd
    httpd.shutdown()
    httpd.server_close()


def _client(server, path, **options):
    host, port = server.server_address
    return TpexQuoteClient(url=f"http://{host}:{port}{path}", **options)


def test_returns_the_decoded_rows_and_last_modified(server, tpex_row):
    server.routes["/ok"] = _json([tpex_row()], last_modified="Mon, 30 Nov 2026 15:30:06 GMT")

    fetched = _client(server, "/ok").fetch()

    assert fetched.payload == [tpex_row()]
    assert fetched.last_modified == "Mon, 30 Nov 2026 15:30:06 GMT"


def test_names_its_source_after_the_openapi_endpoint():
    assert TpexQuoteClient().source_name == "tpex_mainboard_daily_close_quotes"


def test_a_server_error_is_transient(server):
    server.routes["/500"] = _status(500)

    with pytest.raises(FetchError) as caught:
        _client(server, "/500").fetch()

    assert str(caught.value) == "櫃買回應 HTTP 500"
    assert caught.value.transient


def test_a_client_error_is_not_retried(server):
    server.routes["/404"] = _status(404)

    with pytest.raises(FetchError) as caught:
        _client(server, "/404").fetch()

    assert str(caught.value) == "櫃買回應 HTTP 404"
    assert not caught.value.transient


def test_a_slow_response_times_out(server):
    server.routes["/slow"] = _slow

    with pytest.raises(FetchError) as caught:
        _client(server, "/slow", timeout_seconds=0.2).fetch()

    assert str(caught.value) == "櫃買 0.2 秒內沒有回應"
    assert caught.value.transient


def test_an_oversized_response_is_rejected(server, tpex_row):
    server.routes["/big"] = _json([tpex_row()] * 20)

    with pytest.raises(FetchError) as caught:
        _client(server, "/big", max_bytes=1000).fetch()

    assert "超過" in str(caught.value)
    assert not caught.value.transient


def test_a_body_that_is_not_json_is_rejected(server):
    server.routes["/html"] = _text("<html>maintenance</html>")

    with pytest.raises(FetchError) as caught:
        _client(server, "/html").fetch()

    assert str(caught.value) == "櫃買回的不是 JSON"
    assert not caught.value.transient


def test_an_unreachable_host_is_transient():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]  # closed again before the client connects

    with pytest.raises(FetchError) as caught:
        TpexQuoteClient(url=f"http://127.0.0.1:{port}/").fetch()

    assert str(caught.value).startswith("連不上櫃買")
    assert caught.value.transient
