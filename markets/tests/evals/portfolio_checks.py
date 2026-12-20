"""Deterministic checks for a completed portfolio analysis."""

import re
from collections import Counter


def evaluate_portfolio(portfolio: list[dict], quotes: list[dict], news: list[dict], answer: list[dict]) -> dict[str, bool]:
    """Check coverage, output fields, quote consistency and cited news URLs."""
    expected = Counter(item["symbol"] for item in portfolio)
    actual = Counter(item.get("ticker") for item in answer)
    quote_by_symbol = {item["symbol"]: item for item in quotes}
    urls_by_symbol = {
        item["symbol"]: {article["url"] for article in item.get("articles", []) if article.get("url")}
        for item in news
    }
    actions = {"BUY", "HOLD", "SELL", "INSUFFICIENT DATA"}
    valid_fields = all(
        isinstance(item.get("ticker"), str)
        and item.get("action") in actions
        and isinstance(item.get("reason"), str)
        and bool(item["reason"].strip())
        and "current_price" in item
        for item in answer
    )
    matching_prices = all(
        item.get("current_price") == quote_by_symbol.get(item.get("ticker"), {}).get("price")
        for item in answer
    )
    missing_price_safe = all(
        item.get("action") == "INSUFFICIENT DATA"
        for item in answer
        if quote_by_symbol.get(item.get("ticker"), {}).get("price") is None
    )
    citations_valid = all(
        all(url.rstrip(".,;:!?)\"]") in urls_by_symbol.get(item.get("ticker"), set())
            for url in re.findall(r'https?://[^\s<>"\]]+', item.get("reason", "")))
        for item in answer
        if isinstance(item.get("reason"), str)
    )
    return {
        "ticker_coverage": actual == expected and all(count == 1 for count in actual.values()),
        "valid_fields": valid_fields,
        "matching_prices": matching_prices,
        "missing_price_safe": missing_price_safe,
        "citations_valid": citations_valid,
    }
