from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List


SESSION_ORDER = ["pre_market", "regular", "after_hours", "overnight"]
SESSION_LABELS = {
    "pre_market": "盘前",
    "regular": "盘中",
    "after_hours": "盘后",
    "overnight": "夜盘",
}


@dataclass
class TradingSignal:
    symbol: str
    buy_signal: bool
    sell_signal: bool
    buy_score: int
    sell_score: int
    close: float
    reasons: List[str]



def classify_session(hour: int) -> str:
    if 4 <= hour < 9:
        return "pre_market"
    if 9 <= hour < 16:
        return "regular"
    if 16 <= hour < 20:
        return "after_hours"
    return "overnight"



def aggregate_by_session(df):
    import pandas as pd

    if df.empty:
        return pd.DataFrame(columns=["date", "session", "open", "high", "low", "close", "volume"])

    tmp = df.copy()
    tmp["date"] = tmp["Datetime"].dt.date.astype(str)
    tmp["session"] = tmp["Datetime"].dt.hour.map(classify_session)

    agg = (
        tmp.sort_values("Datetime")
        .groupby(["date", "session"], as_index=False)
        .agg(
            open=("Open", "first"),
            high=("High", "max"),
            low=("Low", "min"),
            close=("Close", "last"),
            volume=("Volume", "sum"),
        )
    )

    agg["session"] = pd.Categorical(agg["session"], categories=SESSION_ORDER, ordered=True)
    return agg.sort_values(["date", "session"])



def draw_stacked_volume_chart(symbol: str, agg_df, output_dir: Path) -> Path:
    import matplotlib.pyplot as plt

    output_dir.mkdir(parents=True, exist_ok=True)
    chart_path = output_dir / f"{symbol}_stacked_volume.png"

    if agg_df.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.text(0.5, 0.5, f"{symbol} 无可用数据", ha="center", va="center")
        ax.axis("off")
        fig.savefig(chart_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return chart_path

    pivot = agg_df.pivot_table(index="date", columns="session", values="volume", fill_value=0)
    pivot = pivot.reindex(columns=SESSION_ORDER, fill_value=0)

    fig, ax = plt.subplots(figsize=(12, 6))
    bottom = None
    for session in SESSION_ORDER:
        volumes = pivot[session]
        label = SESSION_LABELS.get(session, session)
        ax.bar(pivot.index, volumes, bottom=bottom, label=label)
        bottom = volumes if bottom is None else bottom + volumes

    ax.set_title(f"{symbol} 近10个交易日分时段成交量堆积图")
    ax.set_xlabel("交易日")
    ax.set_ylabel("成交量")
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)
    return chart_path



def compute_indicators(df):
    work = df.sort_values("Datetime").copy()
    work["ema12"] = work["Close"].ewm(span=12, adjust=False).mean()
    work["ema26"] = work["Close"].ewm(span=26, adjust=False).mean()
    work["macd"] = work["ema12"] - work["ema26"]
    work["signal"] = work["macd"].ewm(span=9, adjust=False).mean()

    delta = work["Close"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, None)
    work["rsi"] = 100 - (100 / (1 + rs))

    work["ma20"] = work["Close"].rolling(20).mean()
    std20 = work["Close"].rolling(20).std()
    work["upper_band"] = work["ma20"] + 2 * std20
    work["lower_band"] = work["ma20"] - 2 * std20
    return work



def suggest_trade_points(symbol: str, df) -> TradingSignal:
    enriched = compute_indicators(df)
    last = enriched.iloc[-1]

    buy_score = 0
    sell_score = 0
    reasons: List[str] = []

    if last["rsi"] == last["rsi"]:
        if last["rsi"] < 30:
            buy_score += 2
            reasons.append("RSI<30，出现超卖")
        elif last["rsi"] > 70:
            sell_score += 2
            reasons.append("RSI>70，出现超买")

    if last["macd"] == last["macd"] and last["signal"] == last["signal"]:
        if last["macd"] > last["signal"]:
            buy_score += 1
            reasons.append("MACD 位于信号线上方")
        elif last["macd"] < last["signal"]:
            sell_score += 1
            reasons.append("MACD 位于信号线下方")

    if last["lower_band"] == last["lower_band"] and last["upper_band"] == last["upper_band"]:
        if last["Close"] <= last["lower_band"]:
            buy_score += 1
            reasons.append("价格靠近布林带下轨")
        if last["Close"] >= last["upper_band"]:
            sell_score += 1
            reasons.append("价格靠近布林带上轨")

    buy_signal = buy_score >= 3
    sell_signal = sell_score >= 3

    return TradingSignal(
        symbol=symbol,
        buy_signal=buy_signal,
        sell_signal=sell_signal,
        buy_score=buy_score,
        sell_score=sell_score,
        close=float(last["Close"]),
        reasons=reasons,
    )



def build_email_table(agg_df) -> str:
    if agg_df.empty:
        return "无可用交易数据。"

    out = ["date,session,open,high,low,close,volume"]
    for _, row in agg_df.iterrows():
        out.append(
            f"{row['date']},{SESSION_LABELS.get(str(row['session']), row['session'])},"
            f"{row['open']:.2f},{row['high']:.2f},{row['low']:.2f},{row['close']:.2f},{int(row['volume'])}"
        )
    return "\n".join(out)



def summarize_signals(signals: List[TradingSignal]) -> str:
    lines = []
    for sig in signals:
        lines.append(
            f"{sig.symbol}: close={sig.close:.2f}, buy_score={sig.buy_score}, sell_score={sig.sell_score}, "
            f"buy={'是' if sig.buy_signal else '否'}, sell={'是' if sig.sell_signal else '否'}"
        )
        if sig.reasons:
            lines.append(f"  依据: {'; '.join(sig.reasons)}")
    return "\n".join(lines)
