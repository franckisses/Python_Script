import unittest
from unittest.mock import patch

from stock_fetcher.fetcher import fetch_quotes


class FakeResponse:
    def __init__(self, payload: str):
        self._payload = payload

    def read(self):
        return self._payload.encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return None


class TestFetcher(unittest.TestCase):
    @patch("stock_fetcher.fetcher.urlopen")
    def test_fetch_quotes_from_csv(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(
            "Symbol,Date,Time,Open,High,Low,Close,Volume\n"
            "nio.us,2026-01-01,15:59:00,4.1,4.2,4.0,4.15,12345\n"
        )

        quotes = fetch_quotes(["NIO"])

        self.assertEqual(len(quotes), 1)
        self.assertEqual(quotes[0].symbol, "NIO")
        self.assertAlmostEqual(quotes[0].close, 4.15)
        self.assertEqual(quotes[0].volume, 12345)


if __name__ == "__main__":
    unittest.main()
