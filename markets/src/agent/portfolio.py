"""Load the local portfolio until a dynamic source is available."""

import json
from pathlib import Path
from typing import TypedDict


class Holding(TypedDict):
    """A stock position and its average purchase price per share in USD."""

    symbol: str
    shares: int
    average_price_usd: float


def load_portfolio(path: Path | None = None) -> list[Holding]:
    """Read holdings from the local JSON file."""
    portfolio_path = path or Path(__file__).resolve().parents[2] / "data" / "portfolio.json"
    with portfolio_path.open(encoding="utf-8") as portfolio_file:
        return json.load(portfolio_file)["holdings"]
