from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable, List
from urllib.parse import quote
from urllib.request import urlopen


@dataclass
class Quote:
    symbol: str
    date: str
    time: str
    close: float
    volume: int
    source: str = "stooq"
    fetched_at_utc: str = ""


def _build_stooq_symbol(symbol: str) -> str:
    return f"{symbol.lower()}.us"


def fetch_quotes(symbols: Iterable[str], timeout: int = 10) -> List[Quote]:
    """Fetch latest quotes from stooq CSV endpoint."""
    stooq_symbols = ",".join(_build_stooq_symbol(s) for s in symbols)
    url = f"https://stooq.com/q/l/?s={quote(stooq_symbols)}&i=1"

    with urlopen(url, timeout=timeout) as resp:
        text = resp.read().decode("utf-8", errors="replace")

    reader = csv.DictReader(io.StringIO(text))
    now_utc = datetime.now(timezone.utc).isoformat()
    quotes: List[Quote] = []
    for row in reader:
        symbol = row.get("Symbol", "").split(".")[0].upper()
        close_raw = row.get("Close", "0")
        volume_raw = row.get("Volume", "0")

        try:
            close = float(close_raw)
        except ValueError:
            close = 0.0

        try:
            volume = int(float(volume_raw))
        except ValueError:
            volume = 0

        quotes.append(
            Quote(
                symbol=symbol,
                date=row.get("Date", ""),
                time=row.get("Time", ""),
                close=close,
                volume=volume,
                fetched_at_utc=now_utc,
            )
        )

    return quotes
