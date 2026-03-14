from __future__ import annotations


def fetch_intraday_history(symbol: str, days: int = 10, interval: str = "60m"):
    import pandas as pd
    import yfinance as yf

    ticker = yf.Ticker(symbol)
    raw = ticker.history(period="1mo", interval=interval, prepost=True, auto_adjust=False)
    if raw.empty:
        return pd.DataFrame(columns=["Datetime", "Open", "High", "Low", "Close", "Volume"])

    df = raw.reset_index().rename(columns={"index": "Datetime"})
    if "Datetime" not in df.columns:
        time_col = df.columns[0]
        df = df.rename(columns={time_col: "Datetime"})

    df = df[["Datetime", "Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])
    df["Datetime"] = pd.to_datetime(df["Datetime"], utc=True).dt.tz_convert("America/New_York")

    trading_days = sorted(df["Datetime"].dt.date.unique())[-days:]
    return df[df["Datetime"].dt.date.isin(trading_days)].copy()
