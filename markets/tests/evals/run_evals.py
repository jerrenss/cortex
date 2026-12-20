"""Run fixed portfolio examples through the graph's real analysis node."""

import asyncio
import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

from agent.graph import Context, State, call_model

from .portfolio_checks import evaluate_portfolio


async def run_case(case: dict, analysis_graph) -> dict:
    """Run one case and score deterministic checks and expected actions."""
    try:
        result = await analysis_graph.ainvoke({
            "portfolio": case["portfolio"],
            "market_data": case["market_data"],
            "market_news": case["market_news"],
        })
        answer = result["answer"]
        checks = evaluate_portfolio(case["portfolio"], case["market_data"], case["market_news"], answer)
        actions = {item["ticker"]: item["action"] for item in answer}
        checks["expected_actions"] = all(actions.get(k) == v for k, v in case["expected_actions"].items())
        return {"case": case["name"], "checks": checks, "answer": answer}
    except Exception as exc:
        return {"case": case["name"], "error": f"{type(exc).__name__}: {exc}"}


async def main() -> int:
    """Evaluate saved examples and print a JSON report."""
    project_root = Path(__file__).resolve().parents[2]
    load_dotenv(project_root / ".env", override=False)
    cases = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))
    analysis_graph = (StateGraph(State, context_schema=Context)
                      .add_node("analyse_portfolio", call_model)
                      .add_edge(START, "analyse_portfolio")
                      .add_edge("analyse_portfolio", END).compile())
    results = [await run_case(case, analysis_graph) for case in cases]
    passed = sum("error" not in result and all(result["checks"].values()) for result in results)
    print(json.dumps({"passed_cases": passed, "total_cases": len(results), "results": results}, indent=2))  # noqa: T201
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
