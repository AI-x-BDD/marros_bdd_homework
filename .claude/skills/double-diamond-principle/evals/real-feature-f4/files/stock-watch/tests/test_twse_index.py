"""Scenarios of features/F2-每天收加權指數的開高低收.feature."""
import unittest

from stockwatch import store, twse_index

ROWS = [
    {"Date": "1151126", "OpeningIndex": "26,900.10", "HighestIndex": "27,050.00",
     "LowestIndex": "26,880.55", "ClosingIndex": "27,001.23"},
    {"Date": "1151127", "OpeningIndex": "27,001.23", "HighestIndex": "27,120.00",
     "LowestIndex": "26,950.00", "ClosingIndex": "27,100.00"},
]


class F2Test(unittest.TestCase):
    def test_saves_every_day_of_the_month(self):
        """存下當月每一天的開高低收"""
        bars = twse_index.parse(ROWS, "t")
        self.assertEqual([(b["data_date"], b["close"]) for b in bars],
                         [("2026-11-26", 27001.23), ("2026-11-27", 27100.0)])

    def test_rerun_keeps_one_row_per_day(self):
        """同一天的資料不重複存"""
        conn = store.connect()
        self.addCleanup(conn.close)
        store.save_bars(conn, twse_index.parse(ROWS, "t1"))
        self.assertEqual(store.save_bars(conn, twse_index.parse(ROWS, "t2")), 0)
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM daily_bar").fetchone(), (2,))


if __name__ == "__main__":
    unittest.main()
