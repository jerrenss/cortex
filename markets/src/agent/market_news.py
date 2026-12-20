"""Retrieve ticker-related headlines from Yahoo Finance."""

import re
from datetime import datetime, timezone

import yfinance as yf
from langchain_core.tools import tool


@tool
def fetch_market_news(tickers: list[str], max_articles: int = 5) -> list[dict]:
    """Fetch recent news references for each ticker from Yahoo Finance.

    Returns article titles, summaries, publisher, publication time and URLs.
    Results are provider-selected and may not all be directly relevant. The
    maximum is 20 articles per ticker. An empty list means no articles returned.
    """
    if not 1 <= max_articles <= 20:
        raise ValueError("max_articles must be between 1 and 20")

    results = []
    for raw_ticker in tickers:
        symbol = raw_ticker.strip().upper()
        if not re.fullmatch(r"[A-Z0-9^][A-Z0-9.\-^=]{0,19}", symbol):
            results.append({"symbol": symbol, "error": "Invalid ticker symbol"})
            continue
        try:
            items = yf.Ticker(symbol).get_news(count=max_articles, tab="news")
            articles = []
            for item in items or []:
                content = item.get("content") or {}
                title = content.get("title")
                url = (content.get("canonicalUrl") or {}).get("url") or (
                    content.get("clickThroughUrl") or {}
                ).get("url")
                if not title or not url:
                    continue
                articles.append({
                    "title": title,
                    "url": url,
                    "publisher": (content.get("provider") or {}).get("displayName"),
                    "published_at": content.get("pubDate"),
                    "summary": content.get("summary") or None,
                })
                if len(articles) >= max_articles:
                    break
            results.append({
                "symbol": symbol,
                "articles": articles,
                "retrieved_at": datetime.now(timezone.utc).isoformat(),
                "source": "Yahoo Finance via yfinance",
            })
        except Exception:
            results.append({"symbol": symbol, "error": "News unavailable; check the ticker and try again"})
    return results
