from unittest.mock import Mock

import pandas as pd

from agent.market_data import fetch_market_data


def test_market_data_reports_bar_and_individual_failures(monkeypatch):
    ticker = Mock()
    ticker.history.return_value = pd.DataFrame(
        {"Close": [100.5], "Volume": [42]},
        index=pd.DatetimeIndex(["2026-12-18T15:59:00-05:00"]),
    )
    ticker.get_history_metadata.return_value = {"currency": "USD", "exchangeName": "NMS"}
    monkeypatch.setattr("agent.market_data.yf.Ticker", lambda symbol: ticker)
    result = fetch_market_data.invoke({"tickers": [" nvda ", "bad ticker"]})
    assert result[0]["symbol"] == "NVDA"
    assert result[0]["price"] == 100.5
    assert result[0]["bar_timestamp"] == "2026-12-18T15:59:00-05:00"
    assert result[0]["currency"] == "USD"
    assert result[1]["error"] == "Invalid ticker symbol"


def test_provider_failure_does_not_stop_other_tickers(monkeypatch):
    def fail(symbol):
        raise RuntimeError("provider unavailable")

    monkeypatch.setattr("agent.market_data.yf.Ticker", fail)
    result = fetch_market_data.invoke({"tickers": ["MU", "AMD"]})
    assert [item["symbol"] for item in result] == ["MU", "AMD"]
    assert all("error" in item for item in result)
