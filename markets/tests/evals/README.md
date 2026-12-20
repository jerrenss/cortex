# Portfolio analysis evaluations

Run fixed synthetic scenarios against the actual analysis node and OpenAI model:

```bash
cd markets
PYTHONPATH=tests uv run python -m evals.run_evals
```

The runner loads `markets/.env`, invokes a graph containing the same analysis node as the production graph, and prints a JSON report. It does not load your portfolio or call Yahoo. It exits with status 1 if any case fails or an API call errors. Each case makes an OpenAI API request and may incur charges. Dates, URLs, prices and news are fictional or fixed test data; quote timestamps will become stale.

The pass rate measures deterministic checks and the explicitly specified expected actions, not investment accuracy or profitability. Cases without an expected action check structure and evidence consistency only. Missing-price actions are also enforced by the analysis node after the model responds, so those checks evaluate the final graph output, not the model's unaided decision. Citation validation checks only URLs that appear in a reason; it does not require a citation or verify factual grounding. Review reasons manually.
