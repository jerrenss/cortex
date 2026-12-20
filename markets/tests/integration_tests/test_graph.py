import importlib
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

module = importlib.import_module("agent.graph")
pytestmark = pytest.mark.anyio


async def test_portfolio_evidence_reaches_model(monkeypatch):
    holdings = [{"symbol": "NVDA", "shares": 2, "average_price_usd": 20.0}]
    monkeypatch.setattr(module, "load_portfolio", lambda: holdings)
    monkeypatch.setattr(module, "fetch_market_data", SimpleNamespace(invoke=lambda args: [{"symbol": args["tickers"][0], "price": 30}]))
    monkeypatch.setattr(module, "fetch_market_news", SimpleNamespace(invoke=lambda args: [{"symbol": args["tickers"][0], "articles": []}]))
    create = AsyncMock(return_value=SimpleNamespace(status="completed", output_text=json.dumps({"recommendations": [{"ticker": "NVDA", "action": "HOLD", "reason": "Risk"}]})))

    class FakeClient:
        async def __aenter__(self):
            return SimpleNamespace(responses=SimpleNamespace(create=create))

        async def __aexit__(self, *args):
            pass

    monkeypatch.setattr(module, "AsyncOpenAI", FakeClient)
    result = await module.graph.ainvoke({"prompt": "Focus on risk"})
    evidence = json.loads(create.await_args.kwargs["input"])
    assert evidence["portfolio"] == holdings
    assert evidence["market_data"][0]["price"] == 30
    assert evidence["market_news"][0]["symbol"] == "NVDA"
    assert evidence["additional_request"] == "Focus on risk"
    assert result["answer"] == [{"ticker": "NVDA", "action": "HOLD", "reason": "Risk", "current_price": 30}]
