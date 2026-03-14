import ssl
import unittest
from unittest.mock import patch
from urllib.error import URLError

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

    @patch("stock_fetcher.fetcher.urlopen")
    def test_ssl_fallback_retries_with_unverified_context(self, mock_urlopen):
        cert_error = ssl.SSLCertVerificationError("certificate verify failed")
        mock_urlopen.side_effect = [
            URLError(cert_error),
            FakeResponse(
                "Symbol,Date,Time,Open,High,Low,Close,Volume\n"
                "nio.us,2026-01-01,15:59:00,4.1,4.2,4.0,4.15,12345\n"
            ),
        ]

        quotes = fetch_quotes(["NIO"], allow_insecure_ssl_fallback=True)

        self.assertEqual(len(quotes), 1)
        self.assertEqual(mock_urlopen.call_count, 2)


if __name__ == "__main__":
    unittest.main()
