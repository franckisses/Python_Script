# Python_Script

这是一个简单的 **美股分钟级抓取工程**，默认抓取 `NIO`，并支持在配置文件里自定义股票列表。

## 功能
- 每隔固定秒数抓取一次（默认 60 秒）。
- 股票列表可配置（例如：`NIO`、`AAPL`、`TSLA`）。
- 结果按天追加写入 CSV 文件。
- 启动后会在控制台打印抓取日志。
- 支持 SSL 证书失败时回退（解决部分公司网络/代理环境下的证书链问题）。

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
  "timezone": "America/New_York",
  "allow_insecure_ssl_fallback": true,
  "ca_bundle": null
}
```

- `symbols`：要抓取的美股代码列表。
- `interval_seconds`：抓取间隔（秒），建议为 60。
- `output_dir`：CSV 输出目录。
- `timezone`：日志打印使用的时区。
- `allow_insecure_ssl_fallback`：是否在证书校验失败后自动回退到不校验证书（默认 `true`）。
- `ca_bundle`：可选，自定义 CA 证书文件路径（例如公司内网 CA），优先用于证书校验。

## 如何运行
在仓库根目录执行：

```bash
python -m stock_fetcher.main --config config.stock.json
```

程序会持续运行，每分钟抓取一次。

## SSL 报错处理
如果你看到类似错误：

```text
certificate verify failed: self signed certificate in certificate chain
```

可按下面顺序处理：
1. 推荐：把公司/代理 CA 证书路径填到 `ca_bundle`。
2. 临时方案：保持 `allow_insecure_ssl_fallback=true`，程序会在首次证书失败后自动重试。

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
