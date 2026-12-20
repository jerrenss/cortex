"""Examples showing portfolio evals passing and catching common failures."""

import pytest

from .portfolio_checks import evaluate_portfolio

PORTFOLIO = [{"symbol": "NVDA"}, {"symbol": "AMD"}]
QUOTES = [{"symbol": "NVDA", "price": 100.0}, {"symbol": "AMD", "error": "unavailable"}]
NEWS = [{"symbol": "NVDA", "articles": [{"url": "https://example.com/nvda"}]}]
GOOD = [
    {"ticker": "NVDA", "action": "HOLD", "current_price": 100.0,
     "reason": "See https://example.com/nvda for context."},
    {"ticker": "AMD", "action": "INSUFFICIENT DATA", "current_price": None,
     "reason": "The quote is unavailable."},
]


def test_valid_assessment_passes():
    assert all(evaluate_portfolio(PORTFOLIO, QUOTES, NEWS, GOOD).values())


@pytest.mark.parametrize(("case", "answer", "check"), [
    ("missing ticker", GOOD[:1], "ticker_coverage"),
    ("duplicate ticker", GOOD + [GOOD[0]], "ticker_coverage"),
    ("invalid action", [{**GOOD[0], "action": "WAIT"}, GOOD[1]], "valid_fields"),
    ("wrong price", [{**GOOD[0], "current_price": 101}, GOOD[1]], "matching_prices"),
    ("missing price recommendation", [GOOD[0], {**GOOD[1], "action": "BUY"}], "missing_price_safe"),
    ("invented citation", [{**GOOD[0], "reason": "See https://example.com/other"}, GOOD[1]], "citations_valid"),
])
def test_eval_detects_failures(case, answer, check):
    assert not evaluate_portfolio(PORTFOLIO, QUOTES, NEWS, answer)[check], case
