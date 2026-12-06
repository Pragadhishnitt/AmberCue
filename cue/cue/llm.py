"""The single model-call boundary, routed directly to Groq (agents) and Gemini (documents).

Every language task goes through `chat_json`:
- Agent tasks (`evidence`, `wording`) use Groq (`GROQ_API_KEY_1`..`GROQ_API_KEY_5`, `GROQ_MODEL`).
- Document tasks (`ingestion`) use Google Gemini (`GOOGLE_API_KEY_1`..`GOOGLE_API_KEY_5`, `GOOGLE_MODEL`).

When a key hits quota, rate-limit, credit exhaustion, or auth errors, `chat_json`
automatically falls back to the next configured API key for that provider.
Transient transport/5xx errors get one bounded retry before falling back.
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

DEFAULT_GOOGLE_MODEL = "gemini-2.5-flash"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

_TASK_PROVIDERS: dict[str, str] = {
    "evidence": "groq",
    "wording": "groq",
    "ingestion": "google",
}

_FALLBACK_STATUSES = frozenset({401, 402, 403, 429})
_QUOTA_MARKERS = ("quota", "rate_limit", "rate limit", "resource_exhausted", "insufficient_quota", "credit", "billing")


@dataclass(frozen=True)
class Target:
    provider: str
    model: str

    @property
    def label(self) -> str:
        return f"{self.provider}:{self.model}"


@dataclass(frozen=True)
class _ProviderResponse:
    content: str
    reported_model: str | None
    prompt_tokens: int | None
    completion_tokens: int | None


class _ProviderHTTPError(Exception):
    def __init__(self, status_code: int, body: str) -> None:
        super().__init__(f"HTTP {status_code}")
        self.status_code = status_code
        self.body = body


def provider_for(task: str) -> str:
    """Return the provider ('groq' or 'google') responsible for `task`."""
    return _TASK_PROVIDERS.get(task.lower(), "groq")


def api_keys_for(provider: str) -> list[str]:
    """Collect configured API keys for `provider` in priority order (1..5, then unsuffixed)."""
    prefix = "GOOGLE" if provider == "google" else "GROQ"
    keys: list[str] = []
    for idx in range(1, 6):
        val = os.environ.get(f"{prefix}_API_KEY_{idx}", "").strip()
        if val and val not in keys:
            keys.append(val)
    single = os.environ.get(f"{prefix}_API_KEY", "").strip()
    if single and single not in keys:
        keys.append(single)
    return keys


def model_for(provider: str) -> str:
    """Return the configured model name for `provider` from env, or its default."""
    if provider == "google":
        return os.environ.get("GOOGLE_MODEL", "").strip() or DEFAULT_GOOGLE_MODEL
    return os.environ.get("GROQ_MODEL", "").strip() or DEFAULT_GROQ_MODEL


def targets_for(task: str) -> list[Target]:
    """Return the configured provider target for `task`, if at least one API key is present."""
    provider = provider_for(task)
    if not api_keys_for(provider):
        return []
    return [Target(provider=provider, model=model_for(provider))]


def configured(task: str) -> bool:
    """True when at least one API key is configured for `task`'s provider."""
    return bool(targets_for(task))


def _prices() -> dict[str, dict[str, float]]:
    path = Path(os.environ.get("CUE_PRICES") or CUE_DIR / "prices.json")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _cost(
    provider: str | None,
    reported_model: str | None,
    prompt_tokens: int | None,
    completion_tokens: int | None,
) -> float | None:
    if prompt_tokens is None or completion_tokens is None or not reported_model:
        return None
    prices = _prices()
    candidates = [reported_model]
    if provider:
        candidates.insert(0, f"{provider}:{reported_model}")
        if provider == "google":
            candidates.insert(1, f"gemini:{reported_model}")
    price = next((prices[c] for c in candidates if c in prices), None)
    if not price:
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


def _should_fallback(status_code: int, body: str) -> bool:
    if status_code in _FALLBACK_STATUSES:
        return True
    lower = body.lower()
    return any(marker in lower for marker in _QUOTA_MARKERS)


def _call_groq(api_key: str, model: str, system: str, user: str, timeout: float) -> _ProviderResponse:
    response = httpx.post(
        GROQ_API_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0,
            "response_format": {"type": "json_object"},
        },
        timeout=timeout,
    )
    if response.status_code >= 400:
        raise _ProviderHTTPError(response.status_code, response.text)
    data = response.json()
    usage = data.get("usage") or {}
    return _ProviderResponse(
        content=data["choices"][0]["message"]["content"],
        reported_model=data.get("model") or model,
        prompt_tokens=usage.get("prompt_tokens"),
        completion_tokens=usage.get("completion_tokens"),
    )


def _call_gemini(api_key: str, model: str, system: str, user: str, timeout: float) -> _ProviderResponse:
    url = f"{GEMINI_API_BASE}/{model}:generateContent"
    response = httpx.post(
        url,
        headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
        json={
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"},
        },
        timeout=timeout,
    )
    if response.status_code >= 400:
        raise _ProviderHTTPError(response.status_code, response.text)
    data = response.json()
    usage = data.get("usageMetadata") or {}
    return _ProviderResponse(
        content=data["candidates"][0]["content"]["parts"][0]["text"],
        reported_model=data.get("modelVersion") or model,
        prompt_tokens=usage.get("promptTokenCount"),
        completion_tokens=usage.get("candidatesTokenCount"),
    )


def chat_json(task: str, system: str, user: str, *, trace_id: str, tool: str) -> dict[str, Any]:
    """Run one language task through Groq or Gemini and return the parsed JSON object.

    Iterates through configured API keys for the task's provider on quota/credit/auth
    failures, with one bounded retry per key on transient transport/5xx errors.
    """
    settings = get_settings()
    provider = provider_for(task)
    keys = api_keys_for(provider)
    model = model_for(provider)
    if not keys:
        raise CueError(
            "model_unavailable",
            f"No API key configured for {provider} ({task}).",
            retryable=False,
        )

    caller = _call_gemini if provider == "google" else _call_groq
    last_error = "no attempt made"

    for key_index, api_key in enumerate(keys, start=1):
        fallback_next_key = False
        for attempt in (1, 2):
            started = time.monotonic()
            record: dict[str, Any] = {
                "kind": "model",
                "task": task,
                "tool": tool,
                "trace_id": trace_id,
                "provider": provider,
                "request_model": model,
                "target": f"{provider}:{model}",
                "key_index": key_index,
                "attempt": attempt,
            }
            retry = False
            try:
                res = caller(api_key, model, system, user, settings.llm_timeout_seconds)
                record["duration_ms"] = round((time.monotonic() - started) * 1000)
                record.update(
                    reported_model=res.reported_model,
                    prompt_tokens=res.prompt_tokens,
                    completion_tokens=res.completion_tokens,
                    cost_usd=_cost(provider, res.reported_model, res.prompt_tokens, res.completion_tokens),
                )
                parsed = json.loads(_strip_fence(res.content))
                if not isinstance(parsed, dict):
                    raise ValueError("model returned JSON that is not an object")
                log_usage({**record, "outcome": "ok"})
                return parsed
            except (httpx.TimeoutException, httpx.TransportError) as exc:
                record["duration_ms"] = round((time.monotonic() - started) * 1000)
                last_error, retry = type(exc).__name__, True
            except _ProviderHTTPError as exc:
                record["duration_ms"] = round((time.monotonic() - started) * 1000)
                last_error = f"HTTP {exc.status_code}"
                if _should_fallback(exc.status_code, exc.body):
                    fallback_next_key = True
                elif exc.status_code >= 500 or exc.status_code == 408:
                    retry = True
            except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
                record.setdefault("duration_ms", round((time.monotonic() - started) * 1000))
                last_error = f"unusable response ({type(exc).__name__})"

            log_usage({**record, "outcome": last_error})
            if fallback_next_key:
                break
            if not retry:
                break
            if attempt == 1:
                time.sleep(0.6)

        if not fallback_next_key and not retry:
            # Non-retryable, non-quota error (e.g. 400 Bad Request or invalid JSON): don't burn remaining keys.
            break

    raise CueError(
        "model_unavailable",
        f"{provider} API did not return a usable answer ({last_error}). Retry the request.",
        retryable=True,
    )


def _strip_fence(content: str | None) -> str:
    content = (content or "").strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[-1].rsplit("```", 1)[0]
    return content
