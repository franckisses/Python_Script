from __future__ import annotations

import argparse
import ssl
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from .config import load_config
from .fetcher import fetch_quotes
from .storage import append_quotes


def run_loop(config_path: str) -> None:
    cfg = load_config(config_path)

    print(
        "[启动] "
        f"symbols={cfg.symbols}, interval={cfg.interval_seconds}s, output_dir={cfg.output_dir}, "
        f"allow_insecure_ssl_fallback={cfg.allow_insecure_ssl_fallback}, ca_bundle={cfg.ca_bundle}"
    )
    while True:
        start = time.time()
        try:
            quotes = fetch_quotes(
                cfg.symbols,
                allow_insecure_ssl_fallback=cfg.allow_insecure_ssl_fallback,
                ca_bundle=cfg.ca_bundle,
            )
            out_file = append_quotes(quotes, cfg.output_dir)

            now_local = datetime.now(ZoneInfo(cfg.timezone)).strftime("%Y-%m-%d %H:%M:%S")
            if quotes:
                preview = ", ".join(f"{q.symbol}:{q.close}" for q in quotes)
                print(f"[{now_local}] 抓取成功 {len(quotes)} 条 -> {out_file} | {preview}")
            else:
                print(f"[{now_local}] 未抓取到有效数据")
        except ssl.SSLCertVerificationError as e:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{now}] SSL 证书校验失败（可在配置里开启回退或配置 CA 证书）: {e}")
        except Exception as e:  # noqa: BLE001
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{now}] 抓取失败: {e}")

        elapsed = time.time() - start
        sleep_s = max(0, cfg.interval_seconds - elapsed)
        time.sleep(sleep_s)


def main() -> None:
    parser = argparse.ArgumentParser(description="每分钟抓取美股行情（默认 NIO）")
    parser.add_argument("--config", default="config.stock.json", help="配置文件路径，默认 config.stock.json")
    args = parser.parse_args()

    run_loop(args.config)


if __name__ == "__main__":
    main()
