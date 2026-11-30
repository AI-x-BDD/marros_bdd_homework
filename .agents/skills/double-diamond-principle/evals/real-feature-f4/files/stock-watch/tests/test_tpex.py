"""Scenarios of features/F1-每天收上櫃股票的盤後行情.feature."""
import unittest

from stockwatch import store, tpex


def row(code, close="104.00", date="1151127", shares="1,234,000"):
    return {"Date": date, "SecuritiesCompanyCode": code, "CompanyName": "x", "Open": "100.00",
            "High": "105.00", "Low": "99.00", "Close": close, "TradingShares": shares}


class F1Test(unittest.TestCase):
    def test_only_four_digit_common_stocks(self):
        """只存 4 碼的普通股"""
        bars = tpex.parse([row("6488"), row("8069"), row("006201"), row("700001")], "t")
        self.assertEqual([b["code"] for b in bars], ["6488", "8069"])

    def test_records_source_fetch_time_and_data_date(self):
        """每筆行情記下來源、取得時間和資料日期"""
        (bar,) = tpex.parse([row("6488")], "2026-11-27T10:00:00+00:00")
        self.assertEqual((bar["source"], bar["fetched_at"], bar["data_date"], bar["volume"]),
                         ("tpex_mainboard_daily_close_quotes", "2026-11-27T10:00:00+00:00", "2026-11-27", 1234000))

    def test_same_data_date_is_not_saved_twice(self):
        """同一個資料日期已經收過，就不再存一次"""
        conn = store.connect()
        self.addCleanup(conn.close)
        self.assertEqual(store.save_bars(conn, tpex.parse([row("6488")], "t1")), 1)
        self.assertEqual(store.save_bars(conn, tpex.parse([row("6488", close="105.00")], "t2")), 0)
        self.assertEqual(conn.execute("SELECT close FROM daily_bar").fetchone(), (104.0,))

    def test_no_trade_keeps_a_row_with_empty_prices(self):
        """當天沒有成交的股票，照樣存一筆，價格留空"""
        r = row("8069", shares="0")
        r.update(Open="----", High="----", Low="----", Close="----")
        (bar,) = tpex.parse([r], "t")
        self.assertEqual((bar["open"], bar["close"], bar["volume"]), (None, None, 0))


if __name__ == "__main__":
    unittest.main()
