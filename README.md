# Python_Script

这是一个简单的 **美股分钟级抓取工程**，默认抓取 `NIO`，并支持在配置文件里自定义股票列表。

## 功能
- 每隔固定秒数抓取一次（默认 60 秒）。
- 股票列表可配置（例如：`NIO`、`AAPL`、`TSLA`）。
- 结果按天追加写入 CSV 文件。
- 启动后会在控制台打印抓取日志。

## 目录结构
- `stock_fetcher/config.py`：加载和校验配置。
- `stock_fetcher/fetcher.py`：请求 Stooq CSV 行情接口并解析。
- `stock_fetcher/storage.py`：保存为本地 CSV。
- `stock_fetcher/main.py`：循环调度入口。
- `config.stock.json`：示例配置。

## 配置说明
编辑 `config.stock.json`：

```json
{
  "symbols": ["NIO", "AAPL", "TSLA"],
  "interval_seconds": 60,
  "output_dir": "data",
  "timezone": "America/New_York"
}
```

- `symbols`：要抓取的美股代码列表。
- `interval_seconds`：抓取间隔（秒），建议为 60。
- `output_dir`：CSV 输出目录。
- `timezone`：日志打印使用的时区。

## 运行方式
在仓库根目录执行：

```bash
python -m stock_fetcher.main --config config.stock.json
```

程序会持续运行，每分钟抓取一次。

## 输出示例
抓取结果将写入：

- `data/quotes_YYYY-MM-DD.csv`

CSV 字段：
- `symbol`
- `date`
- `time`
- `close`
- `volume`
- `source`
- `fetched_at_utc`

## 测试
```bash
python -m unittest discover -s tests -v
```
