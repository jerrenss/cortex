"""Market data lookup using Yahoo Finance for local prototyping."""

import math
import re
from datetime import datetime, timezone

import yfinance as yf
from langchain_core.tools import tool


@tool
def fetch_market_data(tickers: list[str]) -> list[dict]:
    """Fetch the latest available regular-session one-minute bar for each ticker.

    Returns price, currency, bar timestamp, retrieval time and volume, or an error
    for each symbol. Prices may be delayed and are not guaranteed to be real-time.
    """
    results = []
    for raw_ticker in tickers:
        symbol = raw_ticker.strip().upper()
        if not re.fullmatch(r"[A-Z0-9^][A-Z0-9.\-^=]{0,19}", symbol):
            results.append({"symbol": symbol, "error": "Invalid ticker symbol"})
            continue
        try:
            ticker = yf.Ticker(symbol)
            history = ticker.history(period="5d", interval="1m", auto_adjust=False, timeout=10, raise_errors=True)
            history = history.dropna(subset=["Close"])
            if history.empty:
                raise ValueError("No recent price data available")
            bar = history.iloc[-1]
            price = float(bar["Close"])
            if not math.isfinite(price):
                raise ValueError("Price is not finite")
            metadata = ticker.get_history_metadata()
            volume = bar.get("Volume")
            results.append({
                "symbol": symbol,
                "price": price,
                "currency": metadata.get("currency"),
                "exchange": metadata.get("exchangeName"),
                "bar_timestamp": history.index[-1].isoformat(),
                "retrieved_at": datetime.now(timezone.utc).isoformat(),
                "volume": int(volume) if volume is not None and math.isfinite(float(volume)) else None,
                "source": "Yahoo Finance via yfinance",
                "interval": "1m",
            })
        except Exception:
            results.append({"symbol": symbol, "error": "Market data unavailable; check the ticker and try again"})
    return results
