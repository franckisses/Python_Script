from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


@dataclass
class AppConfig:
    symbols: List[str]
    interval_seconds: int = 60
    output_dir: str = "data"
    timezone: str = "America/New_York"
    allow_insecure_ssl_fallback: bool = True
    ca_bundle: Optional[str] = None

    def normalized_symbols(self) -> List[str]:
        """Normalize symbols to uppercase and remove duplicates while preserving order."""
        seen = set()
        result = []
        for raw in self.symbols:
            symbol = raw.strip().upper()
            if symbol and symbol not in seen:
                seen.add(symbol)
                result.append(symbol)
        return result


def load_config(path: str | Path) -> AppConfig:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    symbols = raw.get("symbols", ["NIO"])
    interval_seconds = int(raw.get("interval_seconds", 60))
    output_dir = str(raw.get("output_dir", "data"))
    timezone = str(raw.get("timezone", "America/New_York"))
    allow_insecure_ssl_fallback = bool(raw.get("allow_insecure_ssl_fallback", True))
    ca_bundle_raw = raw.get("ca_bundle")
    ca_bundle = str(ca_bundle_raw).strip() if ca_bundle_raw else None

    cfg = AppConfig(
        symbols=symbols,
        interval_seconds=max(1, interval_seconds),
        output_dir=output_dir,
        timezone=timezone,
        allow_insecure_ssl_fallback=allow_insecure_ssl_fallback,
        ca_bundle=ca_bundle,
    )

    normalized = cfg.normalized_symbols()
    if not normalized:
        raise ValueError("配置中的 symbols 不能为空。")

    cfg.symbols = normalized
    return cfg
