from __future__ import annotations

import csv
import io
import ssl
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Iterable, List, Optional
from urllib.error import URLError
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


def _download_csv(
    url: str,
    timeout: int,
    allow_insecure_ssl_fallback: bool,
    ca_bundle: Optional[str] = None,
) -> str:
    context = ssl.create_default_context(cafile=ca_bundle) if ca_bundle else ssl.create_default_context()

    try:
        with urlopen(url, timeout=timeout, context=context) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except URLError as e:
        cert_error = isinstance(e.reason, ssl.SSLCertVerificationError)
        if cert_error and allow_insecure_ssl_fallback:
            insecure_ctx = ssl._create_unverified_context()
            with urlopen(url, timeout=timeout, context=insecure_ctx) as resp:
                return resp.read().decode("utf-8", errors="replace")
        raise


def fetch_quotes(
    symbols: Iterable[str],
    timeout: int = 10,
    allow_insecure_ssl_fallback: bool = True,
    ca_bundle: Optional[str] = None,
) -> List[Quote]:
    """Fetch latest quotes from stooq CSV endpoint."""
    stooq_symbols = ",".join(_build_stooq_symbol(s) for s in symbols)
    url = f"https://stooq.com/q/l/?s={quote(stooq_symbols)}&i=1"

    text = _download_csv(
        url=url,
        timeout=timeout,
        allow_insecure_ssl_fallback=allow_insecure_ssl_fallback,
        ca_bundle=ca_bundle,
    )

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
