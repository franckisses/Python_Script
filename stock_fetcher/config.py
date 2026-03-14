from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass
class EmailConfig:
    enabled: bool = False
    smtp_host: str = "smtp.qq.com"
    smtp_port: int = 587
    sender: str = ""
    password: str = ""
    recipients: List[str] | None = None
    use_tls: bool = True


@dataclass
class AppConfig:
    symbols: List[str]
    interval_seconds: int = 60
    output_dir: str = "data"
    timezone: str = "America/New_York"
    allow_insecure_ssl_fallback: bool = True
    ca_bundle: Optional[str] = None
    report_days: int = 10
    report_interval: str = "60m"
    email: EmailConfig = field(default_factory=EmailConfig)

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


def _parse_email(raw: dict) -> EmailConfig:
    recipients = raw.get("recipients", []) or []
    return EmailConfig(
        enabled=bool(raw.get("enabled", False)),
        smtp_host=str(raw.get("smtp_host", "smtp.qq.com")),
        smtp_port=int(raw.get("smtp_port", 587)),
        sender=str(raw.get("sender", "")),
        password=str(raw.get("password", "")),
        recipients=[str(x).strip() for x in recipients if str(x).strip()],
        use_tls=bool(raw.get("use_tls", True)),
    )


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
    report_days = max(1, int(raw.get("report_days", 10)))
    report_interval = str(raw.get("report_interval", "60m"))
    email_cfg = _parse_email(raw.get("email", {}))

    cfg = AppConfig(
        symbols=symbols,
        interval_seconds=max(1, interval_seconds),
        output_dir=output_dir,
        timezone=timezone,
        allow_insecure_ssl_fallback=allow_insecure_ssl_fallback,
        ca_bundle=ca_bundle,
        report_days=report_days,
        report_interval=report_interval,
        email=email_cfg,
    )

    normalized = cfg.normalized_symbols()
    if not normalized:
        raise ValueError("配置中的 symbols 不能为空。")

    cfg.symbols = normalized
    return cfg
