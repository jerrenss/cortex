"""A minimal LangGraph node that retrieves a current stock price."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from langgraph.graph import StateGraph
from langgraph.runtime import Runtime
from openai import AsyncOpenAI
from typing_extensions import TypedDict


class Context(TypedDict, total=False):
    """Optional runtime configuration for the market-data request."""

    model_name: str


@dataclass
class State:
    """Input and output state for the market-data request."""

    prompt: str
    answer: str = ""


async def call_model(state: State, runtime: Runtime[Context]) -> dict[str, Any]:
    """Use OpenAI web search to answer the market-data request."""
    client = AsyncOpenAI()

    return {
        "answer": (
            await client.responses.create(
                model=(runtime.context or {}).get("model_name", "gpt-6-luna"),
                reasoning={"effort": "low"},
                tools=[{"type": "web_search"}],
                tool_choice="required",
                instructions=(
                    "You are a financial-data assistant. Use web search for the latest "
                    "market information. Do not present the result as investment advice."
                ),
                input=state.prompt,
            )
        ).output_text
    }


# Define the graph
graph = (
    StateGraph(State, context_schema=Context)
    .add_node(call_model)
    .add_edge("__start__", "call_model")
    .compile(name="Markets Graph")
)
