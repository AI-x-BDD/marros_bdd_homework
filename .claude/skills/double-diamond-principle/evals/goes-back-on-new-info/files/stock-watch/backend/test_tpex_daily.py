import sqlite3
import unittest

from tpex_daily import common_stocks, roc_to_iso, save


def row(code: str, date: str = "1151127") -> dict:
    return {
        "Date": date, "SecuritiesCompanyCode": code, "CompanyName": "x",
        "Open": "1", "High": "1", "Low": "1", "Close": "1", "TradingShares": "1000",
    }


class CommonStocksTest(unittest.TestCase):
    def test_keeps_only_four_digit_common_stocks(self):
        rows = [row("6488"), row("006201"), row("00679B"), row("714012")]
        self.assertEqual([r["SecuritiesCompanyCode"] for r in common_stocks(rows)], ["6488"])


class RocToIsoTest(unittest.TestCase):
    def test_converts_roc_year(self):
        self.assertEqual(roc_to_iso("1151127"), "2026-11-27")


class SaveTest(unittest.TestCase):
    def test_records_source_and_fetch_time(self):
        conn = sqlite3.connect(":memory:")
        save(conn, [row("6488")], "2026-11-27T07:30:00+00:00")
        self.assertEqual(
            conn.execute("SELECT data_date, source, fetched_at FROM daily_quote").fetchone(),
            ("2026-11-27", "tpex_mainboard_daily_close_quotes", "2026-11-27T07:30:00+00:00"),
        )

    def test_same_day_is_not_saved_twice(self):
        conn = sqlite3.connect(":memory:")
        save(conn, [row("6488")], "t1")
        self.assertEqual(save(conn, [row("6488")], "t2"), 0)


if __name__ == "__main__":
    unittest.main()
