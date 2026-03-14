from __future__ import annotations

import argparse
import ssl
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .analysis import (
    aggregate_by_session,
    build_email_table,
    draw_stacked_volume_chart,
    suggest_trade_points,
    summarize_signals,
)
from .config import load_config
from .emailer import send_email
from .fetcher import fetch_quotes
from .market_data import fetch_intraday_history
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


def run_report_once(config_path: str) -> None:
    cfg = load_config(config_path)
    out_dir = Path(cfg.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    attachments = []
    all_signals = []
    body_sections = [f"美股近{cfg.report_days}个交易日分时段统计"]

    for symbol in cfg.symbols:
        try:
            df = fetch_intraday_history(symbol, days=cfg.report_days, interval=cfg.report_interval)
        except ModuleNotFoundError as e:
            raise RuntimeError("报告模式依赖 pandas/yfinance/matplotlib，请先安装后再执行。") from e
        agg = aggregate_by_session(df)
        chart = draw_stacked_volume_chart(symbol, agg, out_dir)
        sig = suggest_trade_points(symbol, df) if not df.empty else None

        attachments.append(chart)
        csv_path = out_dir / f"{symbol}_session_summary.csv"
        agg.to_csv(csv_path, index=False)
        attachments.append(csv_path)

        body_sections.append(f"\n[{symbol}]\n{build_email_table(agg)}")
        if sig:
            all_signals.append(sig)

    body_sections.append("\n短线买卖点建议（技术指标评分法）")
    body_sections.append(summarize_signals(all_signals) if all_signals else "无可用信号")
    body = "\n".join(body_sections)

    if cfg.email.enabled:
        if not cfg.email.recipients:
            raise ValueError("email.enabled=true 时 recipients 不能为空")
        send_email(
            smtp_host=cfg.email.smtp_host,
            smtp_port=cfg.email.smtp_port,
            sender=cfg.email.sender,
            password=cfg.email.password,
            recipients=cfg.email.recipients,
            subject=f"美股报告 {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            body=body,
            attachments=attachments,
            use_tls=cfg.email.use_tls,
        )
        print(f"报告已发送到: {cfg.email.recipients}")
    else:
        txt = out_dir / "report_preview.txt"
        txt.write_text(body, encoding="utf-8")
        print(f"邮箱未启用，报告已保存到: {txt}")


def main() -> None:
    parser = argparse.ArgumentParser(description="美股抓取与报告工具")
    parser.add_argument("--config", default="config.stock.json", help="配置文件路径，默认 config.stock.json")
    parser.add_argument("--report-once", action="store_true", help="执行一次10日分时段报告与短线信号分析")
    args = parser.parse_args()

    if args.report_once:
        run_report_once(args.config)
    else:
        run_loop(args.config)


if __name__ == "__main__":
    main()
