from unittest.mock import Mock

import pytest

from agent.market_news import fetch_market_news


def test_news_extracts_reference_fields_and_skips_incomplete_articles(monkeypatch):
    ticker = Mock()
    ticker.get_news.return_value = [
        {"content": {"title": "Example", "canonicalUrl": {"url": "https://example.com/story"},
                     "provider": {"displayName": "Example News"}, "pubDate": "2026-12-20T10:00:00Z",
                     "summary": "An article."}},
        {"content": {"title": "Missing link"}},
    ]
    monkeypatch.setattr("agent.market_news.yf.Ticker", lambda symbol: ticker)
    results = fetch_market_news.invoke({"tickers": [" nvda ", "bad ticker"]})
    assert results[0]["symbol"] == "NVDA"
    assert results[0]["articles"] == [{"title": "Example", "url": "https://example.com/story",
        "publisher": "Example News", "published_at": "2026-12-20T10:00:00Z", "summary": "An article."}]
    assert results[1]["error"] == "Invalid ticker symbol"


def test_provider_failure_is_isolated_and_empty_results_are_valid(monkeypatch):
    def make_ticker(symbol):
        if symbol == "MU":
            raise RuntimeError("unavailable")
        ticker = Mock()
        ticker.get_news.return_value = []
        return ticker

    monkeypatch.setattr("agent.market_news.yf.Ticker", make_ticker)
    results = fetch_market_news.invoke({"tickers": ["MU", "AMD"]})
    assert "error" in results[0]
    assert results[1]["articles"] == []


def test_article_limit_is_validated():
    with pytest.raises(ValueError, match="max_articles"):
        fetch_market_news.invoke({"tickers": ["NVDA"], "max_articles": 0})
