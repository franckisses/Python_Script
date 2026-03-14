import json
import tempfile
import unittest
from pathlib import Path

from stock_fetcher.config import load_config


class TestConfig(unittest.TestCase):
    def test_load_config_normalizes_symbols(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "cfg.json"
            cfg_path.write_text(
                json.dumps(
                    {
                        "symbols": [" nio ", "AAPL", "nio", ""],
                        "interval_seconds": 0,
                    }
                ),
                encoding="utf-8",
            )

            cfg = load_config(cfg_path)

            self.assertEqual(cfg.symbols, ["NIO", "AAPL"])
            self.assertEqual(cfg.interval_seconds, 1)
            self.assertTrue(cfg.allow_insecure_ssl_fallback)
            self.assertIsNone(cfg.ca_bundle)


if __name__ == "__main__":
    unittest.main()
