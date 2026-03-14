# Python_Script

这是一个 **美股抓取 + 短线交易信号分析** 工程，支持：

1. 可配置股票池抓取。
2. 统计最近 10 个交易日的 **盘前 / 盘中 / 盘后 / 夜盘** OHLCV。
3. 按时序输出成交量堆积图，并支持邮件发送。
4. 使用常见技术分析理论（RSI/MACD/布林带）生成短线买卖点评分。

## 功能概览

### 功能 1：10 日分时段数据 + 图表 + 邮件
- 数据源：`yfinance` 分钟级数据（默认 60m，含扩展时段 `prepost=True`）。
- 时段划分（美东时间）：
  - 盘前：04:00-09:00
  - 盘中：09:00-16:00
  - 盘后：16:00-20:00
  - 夜盘：20:00-次日 04:00
- 输出：
  - 每只股票一张成交量堆积图 `*_stacked_volume.png`
  - 每只股票一份分时段汇总 CSV `*_session_summary.csv`
  - 报告正文（可发邮件，也可写入本地 `report_preview.txt`）

### 功能 2：短线低买高卖建议
- 采用市场常见技术指标：
  - RSI（超买超卖）
  - MACD（趋势方向）
  - 布林带（价格相对波动区间）
- 给出买入/卖出评分：
  - `buy_score >= 3` -> 建议关注买点
  - `sell_score >= 3` -> 建议关注卖点

> 提示：这只是规则化信号，不构成投资建议。请结合风险控制（仓位、止损、回撤）使用。

## 目录结构
- `stock_fetcher/main.py`：入口（循环抓取 / 一次性报告模式）
- `stock_fetcher/market_data.py`：抓取近 10 交易日分钟数据
- `stock_fetcher/analysis.py`：分时段聚合、堆积图、交易信号
- `stock_fetcher/emailer.py`：邮件发送
- `stock_fetcher/fetcher.py`：原有 stooq 快速抓取
- `stock_fetcher/storage.py`：CSV 追加写入
- `stock_fetcher/config.py`：配置解析

## 配置说明
编辑 `config.stock.json`：

```json
{
  "symbols": ["NIO", "AAPL", "TSLA"],
  "interval_seconds": 60,
  "output_dir": "data",
  "timezone": "America/New_York",
  "allow_insecure_ssl_fallback": true,
  "ca_bundle": null,

  "report_days": 10,
  "report_interval": "60m",

  "email": {
    "enabled": false,
    "smtp_host": "smtp.qq.com",
    "smtp_port": 587,
    "sender": "your_email@example.com",
    "password": "your_smtp_password",
    "recipients": ["receiver@example.com"],
    "use_tls": true
  }
}
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 如何运行

### A. 原有实时抓取（每分钟）
```bash
python -m stock_fetcher.main --config config.stock.json
```

### B. 一次性生成 10 日报告（推荐）
```bash
python -m stock_fetcher.main --config config.stock.json --report-once
```

- `email.enabled=true`：自动发邮件（附图 + CSV）
- `email.enabled=false`：只在本地输出报告预览

## 测试
```bash
python -m unittest discover -s tests -v
```
