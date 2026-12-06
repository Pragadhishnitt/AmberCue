"""Summarise the usage log: response time per tool, tokens and cost per model task.

    python -m cue.usage
"""

from __future__ import annotations

import json
import statistics
from collections import defaultdict

from cue.config import get_settings
from cue.llm import _cost


def _pct(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, round(q * (len(ordered) - 1)))]


def summarise() -> dict:
    path = get_settings().usage_log
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.is_file() else []
    tools, models = defaultdict(list), defaultdict(list)
    for row in rows:
        if row.get("kind") == "model":
            # Re-price from the current prices.json, so a corrected price applies to past calls too.
            provider = row.get("provider")
            reported = row.get("reported_model")
            if not reported and ":" in str(row.get("target", "")):
                p, _, m = str(row["target"]).partition(":")
                provider, reported = provider or p, m
            row["cost_usd"] = _cost(provider, reported, row.get("prompt_tokens"), row.get("completion_tokens"))
        if row.get("kind") == "tool" and row.get("outcome") == "ok":
            tools[row["tool"]].append(row)
        elif row.get("kind") == "model":
            label = row.get("reported_model") or row.get("target")
            if row.get("provider") and row.get("reported_model"):
                via = f" via {row['config_id']}" if row.get("config_id") else ""
                label = f"{row['provider']}:{row['reported_model']}{via}"
            models[(row["task"], label)].append(row)
    with_model = {r["trace_id"] for r in rows if r.get("kind") == "model"}
    cost_by_trace: dict[str, float] = defaultdict(float)
    for row in rows:
        if row.get("kind") == "model" and row.get("cost_usd") is not None:
            cost_by_trace[row["trace_id"]] += row["cost_usd"]
    out = {"tools": {}, "models": {}}
    for name, items in sorted(tools.items()):
        ms = [r["duration_ms"] for r in items]
        model_ms = [r["duration_ms"] for r in items if r["trace_id"] in with_model]
        costs = [cost_by_trace[r["trace_id"]] for r in items if r["trace_id"] in cost_by_trace]
        out["tools"][name] = {
            "calls": len(ms),
            "median_ms": round(statistics.median(ms)),
            "p95_ms": round(_pct(ms, 0.95)),
            "calls_using_a_model": len(model_ms),
            "median_ms_when_using_a_model": round(statistics.median(model_ms)) if model_ms else None,
            "avg_cost_usd_when_using_a_model": round(statistics.mean(costs), 6) if costs else None,
        }
    for (task, target), items in sorted(models.items()):
        ok = [r for r in items if r.get("outcome") == "ok"]
        costs = [r["cost_usd"] for r in ok if r.get("cost_usd") is not None]
        out["models"][f"{task} via {target}"] = {
            "calls": len(items),
            "failed": len(items) - len(ok),
            "median_ms": round(statistics.median([r["duration_ms"] for r in ok])) if ok else None,
            "avg_prompt_tokens": round(statistics.mean([r["prompt_tokens"] or 0 for r in ok])) if ok else None,
            "avg_completion_tokens": round(statistics.mean([r["completion_tokens"] or 0 for r in ok])) if ok else None,
            "avg_cost_usd": round(statistics.mean(costs), 6) if costs else None,
        }
    return out


if __name__ == "__main__":
    print(json.dumps(summarise(), indent=2))
