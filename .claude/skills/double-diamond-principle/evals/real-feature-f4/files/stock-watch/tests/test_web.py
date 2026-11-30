"""Scenarios of features/F3-日K線頁.feature (page and API)."""
import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from stockwatch import web
from tests.support import db_with_testdata


class F3WebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = db_with_testdata()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), web.make_handler(cls.conn))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.conn.close()

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as resp:
            return resp.read().decode()

    def test_api_returns_daily_bars_in_lots(self):
        """在日 K 頁選一檔上櫃股票，看得到它每天的開高低收和張數"""
        data = json.loads(self.get("/api/kline?market=tpex&code=6488"))
        self.assertEqual(len(data["bars"]), 30)
        first = data["bars"][0]
        self.assertEqual((first["date"], first["close"]), ("2026-10-19", 486.0))
        self.assertIsInstance(first["volume_lots"], int)

    def test_page_is_served(self):
        """打開日 K 頁"""
        self.assertIn("看日 K", self.get("/"))


if __name__ == "__main__":
    unittest.main()
