"""Tests for the evaluation runner without external API calls."""

import pytest

from .run_evals import run_case


@pytest.mark.anyio
async def test_runner_scores_actual_result():
    class FakeGraph:
        async def ainvoke(self, state):
            assert state["portfolio"][0]["symbol"] == "AMD"
            return {"answer": [{"ticker": "AMD", "action": "INSUFFICIENT DATA", "current_price": None, "reason": "Missing quote"}]}

    case = {"name": "missing", "portfolio": [{"symbol": "AMD"}], "market_data": [{"symbol": "AMD", "error": "unavailable"}], "market_news": [], "expected_actions": {"AMD": "INSUFFICIENT DATA"}}
    result = await run_case(case, FakeGraph())
    assert all(result["checks"].values())


@pytest.mark.anyio
async def test_runner_reports_model_failure():
    class FakeGraph:
        async def ainvoke(self, state):
            raise RuntimeError("model unavailable")

    case = {"name": "failure", "portfolio": [], "market_data": [], "market_news": [], "expected_actions": {}}
    result = await run_case(case, FakeGraph())
    assert "model unavailable" in result["error"]
