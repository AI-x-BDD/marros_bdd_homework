"""Scenarios of features/F3-日K線頁.feature (data side)."""
import unittest

from stockwatch import kline
from tests.support import db_with_testdata


class F3KlineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = db_with_testdata()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_otc_stock_days_oldest_first(self):
        """上櫃個股的日 K 由舊到新排好"""
        bars = kline.daily_bars(self.conn, "tpex", "6488")
        self.assertEqual(len(bars), 30)
        self.assertEqual((bars[0].data_date, bars[-1].data_date), ("2026-10-19", "2026-11-27"))
        self.assertEqual((bars[0].open, bars[0].close), (500.0, 486.0))

    def test_taiex_has_no_volume(self):
        """加權指數也看得到日 K，沒有量"""
        bars = kline.daily_bars(self.conn, "index", "TAIEX")
        self.assertEqual(len(bars), 30)
        self.assertIsNone(bars[0].volume)

    def test_volume_shown_in_lots(self):
        """量存股，畫面顯示張，四捨五入到整數張"""
        self.assertEqual([kline.to_lots(s) for s in (1_234_499, 1_234_500, None)], [1234, 1235, None])


if __name__ == "__main__":
    unittest.main()
