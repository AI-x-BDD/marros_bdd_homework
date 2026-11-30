from stock_watch.twse.index_client import DEFAULT_URL, TwseIndexClient


def test_names_its_source_after_the_openapi_endpoint():
    client = TwseIndexClient()
    assert client.source_name == "indicesReport/MI_5MINS_HIST"
    assert DEFAULT_URL == "https://openapi.twse.com.tw/v1/indicesReport/MI_5MINS_HIST"


def test_names_twse_in_failure_reasons():
    # Port 1 refuses connections, so the reason shows which exchange failed.
    try:
        TwseIndexClient(url="http://127.0.0.1:1/").fetch()
    except Exception as error:  # noqa: BLE001 - the message is what is under test
        assert str(error).startswith("連不上證交所")
    else:
        raise AssertionError("expected a FetchError")
