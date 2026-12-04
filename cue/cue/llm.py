"""The single model-call boundary.

Every language task goes through `chat_json`. It speaks the OpenAI-style chat
API, so the same code reaches Groq, Gemini, OpenAI, OpenRouter, a local Ollama
model or a Portkey gateway by changing `CUE_LLM_TARGETS`.

Policy: one retry per target on timeout or 5xx, then the next target. A 429 moves
to the next target at once. Each
attempt is written to the usage log with task, model, duration, tokens and cost
(cost is null when no price is configured: an unavailable cost is unknown).
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx

from cue.config import CUE_DIR, get_settings
from cue.errors import CueError

PROVIDERS: dict[str, dict[str, str]] = {
    "groq": {"base_url": "https://api.groq.com/openai/v1", "key_env": "GROQ_API_KEY"},
    "gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai", "key_env": "GEMINI_API_KEY"},
    "openai": {"base_url": "https://api.openai.com/v1", "key_env": "OPENAI_API_KEY"},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "key_env": "OPENROUTER_API_KEY"},
    # Open-weight model served on this machine: nothing leaves it and no key is needed.
    "ollama": {"base_url": "http://localhost:11434/v1", "key_env": ""},
    # Portkey gateway: the target's model is the request model, the saved Config
    # ID comes from PORTKEY_<TASK>_CONFIG_ID as in the team contract.
    "portkey": {"base_url": "https://api.portkey.ai/v1", "key_env": "PORTKEY_API_KEY"},
}


@dataclass(frozen=True)
class Target:
    provider: str
    model: str

    @property
    def label(self) -> str:
        return f"{self.provider}:{self.model}"


def targets_for(task: str) -> list[Target]:
    raw = os.environ.get(f"CUE_LLM_TARGETS_{task.upper()}") or get_settings().llm_targets
    out = []
    for item in raw.split(","):
        provider, _, model = item.strip().partition(":")
        if provider in PROVIDERS and model:
            out.append(Target(provider, model))
    return out


def configured(task: str) -> bool:
    return any(_usable(t) for t in targets_for(task))


def _usable(target: Target) -> bool:
    key_env = PROVIDERS[target.provider]["key_env"]
    return not key_env or bool(os.environ.get(key_env))


def _prices() -> dict[str, dict[str, float]]:
    path = Path(os.environ.get("CUE_PRICES") or CUE_DIR / "prices.json")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _cost(target: Target, prompt_tokens: int | None, completion_tokens: int | None) -> float | None:
    price = _prices().get(target.label)
    if not price or prompt_tokens is None or completion_tokens is None:
        return None
    return round(
        prompt_tokens / 1e6 * price["input_per_mtok"] + completion_tokens / 1e6 * price["output_per_mtok"], 6
    )


def log_usage(record: dict[str, Any]) -> None:
    path = get_settings().usage_log
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **record}) + "\n")
    except OSError:
        pass  # Logging must never fail a tool call.


def _request(target: Target, task: str, messages: list[dict[str, str]], timeout: float) -> httpx.Response:
    spec = PROVIDERS[target.provider]
    base_url = os.environ.get(f"{target.provider.upper()}_BASE_URL") or spec["base_url"]
    headers = {"Content-Type": "application/json"}
    key = os.environ.get(spec["key_env"], "") if spec["key_env"] else ""
    if target.provider == "portkey":
        headers["x-portkey-api-key"] = key
        config_id = os.environ.get(f"PORTKEY_{task.upper()}_CONFIG_ID", "")
        if config_id:
            headers["x-portkey-config"] = config_id
    elif key:
        headers["Authorization"] = f"Bearer {key}"
    body: dict[str, Any] = {
        "model": target.model,
        "messages": messages,
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }
    extra = os.environ.get(f"CUE_LLM_EXTRA_{target.provider.upper()}")
    if extra:
        body.update(json.loads(extra))
    return httpx.post(f"{base_url}/chat/completions", headers=headers, json=body, timeout=timeout)


def chat_json(task: str, system: str, user: str, *, trace_id: str, tool: str) -> dict[str, Any]:
    """Run one language task and return the parsed JSON object.

    Raises CueError('model_unavailable') when every target fails, so the caller
    can report a recoverable error instead of inventing an answer.
    """
    settings = get_settings()
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    targets = [t for t in targets_for(task) if _usable(t)]
    if not targets:
        raise CueError("model_unavailable", "No language model is configured for this task.", retryable=False)

    last_error = "no attempt made"
    for index, target in enumerate(targets):
        for attempt in (1, 2):
            started = time.monotonic()
            record: dict[str, Any] = {
                "kind": "model", "task": task, "tool": tool, "trace_id": trace_id,
                "target": target.label, "attempt": attempt, "fallback": index > 0,
            }
            retry = False
            try:
                response = _request(target, task, messages, settings.llm_timeout_seconds)
                record["duration_ms"] = round((time.monotonic() - started) * 1000)
                if response.status_code == 429:
                    # Rate limited: waiting out the window would stall the caller, so
                    # go straight to the next target.
                    last_error = "HTTP 429"
                elif response.status_code >= 500:
                    last_error, retry = f"HTTP {response.status_code}", True
                elif response.status_code >= 400:
                    last_error = f"HTTP {response.status_code}"
                else:
                    payload = response.json()
                    usage = payload.get("usage") or {}
                    record.update(
                        reported_model=payload.get("model"),
                        prompt_tokens=usage.get("prompt_tokens"),
                        completion_tokens=usage.get("completion_tokens"),
                        cost_usd=_cost(target, usage.get("prompt_tokens"), usage.get("completion_tokens")),
                    )
                    content = payload["choices"][0]["message"]["content"]
                    parsed = json.loads(_strip_fence(content))
                    if not isinstance(parsed, dict):
                        raise ValueError("model returned JSON that is not an object")
                    log_usage({**record, "outcome": "ok"})
                    return parsed
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                record["duration_ms"] = round((time.monotonic() - started) * 1000)
                last_error, retry = type(exc).__name__, True
            except (ValueError, KeyError, IndexError, TypeError) as exc:
                last_error = f"unusable response ({type(exc).__name__})"
            log_usage({**record, "outcome": last_error})
            if not retry:
                break
            if attempt == 1:
                time.sleep(0.6)
    raise CueError(
        "model_unavailable",
        f"The language model did not return a usable answer ({last_error}). Retry the request.",
        retryable=True,
    )


def _strip_fence(content: str) -> str:
    content = (content or "").strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[-1].rsplit("```", 1)[0]
    return content
