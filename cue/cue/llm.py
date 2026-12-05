"""The single model-call boundary, routed through Portkey AI Gateway.

Every language task goes through `chat_json` using a server-side Portkey Config ID
(`PORTKEY_<TASK>_CONFIG_ID`, falling back to `PORTKEY_AGENTS_CONFIG_ID` for
specialist tasks or `PORTKEY_DOCUMENTS_CONFIG_ID` for document ingestion).
Provider selection, model overrides and fallbacks live in the saved Portkey
Config. In Python we enforce one bounded retry on transient transport/5xx errors
and write every attempt to the usage log with task, Config ID, trace ID,
reported model, duration, tokens and cost (null when no price is configured).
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
from portkey_ai import Portkey
from portkey_ai._vendor.openai import (
    APIConnectionError as OpenAIConnectionError,
    APIError as OpenAIError,
    APIStatusError as OpenAIStatusError,
    APITimeoutError as OpenAITimeoutError,
    InternalServerError as OpenAIInternalServerError,
    RateLimitError as OpenAIRateLimitError,
)
from portkey_ai.api_resources.exceptions import (
    APIConnectionError,
    APIError,
    APIStatusError,
    APITimeoutError,
    InternalServerError,
    RateLimitError,
)

from cue.config import CUE_DIR, get_settings
from cue.errors import CueError

DEFAULT_REQUEST_MODEL = "gpt-4o-mini"

_TASK_CONFIG_ENVS: dict[str, tuple[str, ...]] = {
    "evidence": ("PORTKEY_EVIDENCE_CONFIG_ID", "PORTKEY_AGENTS_CONFIG_ID", "PORTKEY_CONFIG_ID"),
    "wording": ("PORTKEY_WORDING_CONFIG_ID", "PORTKEY_AGENTS_CONFIG_ID", "PORTKEY_CONFIG_ID"),
    "ingestion": ("PORTKEY_INGESTION_CONFIG_ID", "PORTKEY_DOCUMENTS_CONFIG_ID", "PORTKEY_CONFIG_ID"),
}
_TASK_MODEL_ENVS: dict[str, tuple[str, ...]] = {
    "evidence": ("PORTKEY_EVIDENCE_REQUEST_MODEL", "PORTKEY_REQUEST_MODEL"),
    "wording": ("PORTKEY_WORDING_REQUEST_MODEL", "PORTKEY_REQUEST_MODEL"),
    "ingestion": ("PORTKEY_INGESTION_REQUEST_MODEL", "PORTKEY_REQUEST_MODEL"),
}

_RETRYABLE_ERRORS = (
    APITimeoutError,
    APIConnectionError,
    InternalServerError,
    OpenAITimeoutError,
    OpenAIConnectionError,
    OpenAIInternalServerError,
    httpx.TimeoutException,
    httpx.TransportError,
)
_RATE_LIMIT_ERRORS = (RateLimitError, OpenAIRateLimitError)
_STATUS_ERRORS = (APIStatusError, OpenAIStatusError)
_BASE_API_ERRORS = (APIError, OpenAIError)


@dataclass(frozen=True)
class Target:
    config_id: str
    request_model: str

    @property
    def label(self) -> str:
        return f"portkey:{self.config_id}:{self.request_model}"


def _first_env(names: tuple[str, ...]) -> str:
    for name in names:
        val = os.environ.get(name, "").strip()
        if val:
            return val
    return ""


def targets_for(task: str) -> list[Target]:
    """Return the configured Portkey target for `task`, if a Config ID is present."""
    key = task.lower()
    cfg_envs = _TASK_CONFIG_ENVS.get(key, (f"PORTKEY_{task.upper()}_CONFIG_ID", "PORTKEY_CONFIG_ID"))
    model_envs = _TASK_MODEL_ENVS.get(key, (f"PORTKEY_{task.upper()}_REQUEST_MODEL", "PORTKEY_REQUEST_MODEL"))
    config_id = _first_env(cfg_envs)
    if not config_id:
        return []
    request_model = _first_env(model_envs) or DEFAULT_REQUEST_MODEL
    return [Target(config_id=config_id, request_model=request_model)]


def configured(task: str) -> bool:
    """True when both PORTKEY_API_KEY and a saved Config ID for `task` are present."""
    api_key = os.environ.get("PORTKEY_API_KEY", "").strip() or get_settings().portkey_api_key
    return bool(api_key and targets_for(task))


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


def _build_gateway(api_key: str) -> Portkey:
    base_url = os.environ.get("PORTKEY_BASE_URL", "").strip() or get_settings().portkey_base_url
    kwargs: dict[str, Any] = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url
    return Portkey(**kwargs)


def chat_json(task: str, system: str, user: str, *, trace_id: str, tool: str) -> dict[str, Any]:
    """Run one language task through Portkey and return the parsed JSON object.

    Raises CueError('model_unavailable') when Portkey is unconfigured or fails,
    so the caller reports a recoverable error instead of inventing an answer.
    """
    settings = get_settings()
    api_key = os.environ.get("PORTKEY_API_KEY", "").strip() or settings.portkey_api_key
    targets = targets_for(task)
    if not api_key or not targets:
        raise CueError(
            "model_unavailable",
            "Portkey API key or Config ID is not configured for this task.",
            retryable=False,
        )

    target = targets[0]
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    gateway = _build_gateway(api_key)
    client = gateway.with_options(config=target.config_id, trace_id=trace_id)

    last_error = "no attempt made"
    for attempt in (1, 2):
        started = time.monotonic()
        record: dict[str, Any] = {
            "kind": "model",
            "task": task,
            "tool": tool,
            "trace_id": trace_id,
            "config_id": target.config_id,
            "request_model": target.request_model,
            "target": target.label,
            "attempt": attempt,
        }
        retry = False
        try:
            response = client.chat.completions.create(
                model=target.request_model,
                messages=messages,
                temperature=0,
                response_format={"type": "json_object"},
                timeout=settings.llm_timeout_seconds,
            )
            record["duration_ms"] = round((time.monotonic() - started) * 1000)

            headers = getattr(response, "_headers", None) or {}
            provider = getattr(response, "provider", None) or headers.get("x-portkey-provider")
            reported_model = getattr(response, "model", None)
            usage = getattr(response, "usage", None)
            prompt_tokens = getattr(usage, "prompt_tokens", None) if usage is not None else None
            completion_tokens = getattr(usage, "completion_tokens", None) if usage is not None else None
            record.update(
                portkey_trace_id=headers.get("x-portkey-trace-id") or trace_id,
                provider=provider,
                reported_model=reported_model,
                selected_target=headers.get("x-portkey-last-used-option-index"),
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                cost_usd=_cost(provider, reported_model, prompt_tokens, completion_tokens),
            )
            content = response.choices[0].message.content
            parsed = json.loads(_strip_fence(content))
            if not isinstance(parsed, dict):
                raise ValueError("model returned JSON that is not an object")
            log_usage({**record, "outcome": "ok"})
            return parsed
        except _RETRYABLE_ERRORS as exc:
            record["duration_ms"] = round((time.monotonic() - started) * 1000)
            last_error, retry = type(exc).__name__, True
        except _RATE_LIMIT_ERRORS:
            record["duration_ms"] = round((time.monotonic() - started) * 1000)
            last_error = "HTTP 429"
        except _STATUS_ERRORS as exc:
            record["duration_ms"] = round((time.monotonic() - started) * 1000)
            status_code = getattr(exc, "status_code", 0) or 0
            last_error = f"HTTP {status_code}" if status_code else type(exc).__name__
            retry = status_code >= 500 or status_code == 408
        except _BASE_API_ERRORS as exc:
            record["duration_ms"] = round((time.monotonic() - started) * 1000)
            last_error = type(exc).__name__
        except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
            record.setdefault("duration_ms", round((time.monotonic() - started) * 1000))
            last_error = f"unusable response ({type(exc).__name__})"

        log_usage({**record, "outcome": last_error})
        if not retry:
            break
        if attempt == 1:
            time.sleep(0.6)

    raise CueError(
        "model_unavailable",
        f"Portkey gateway did not return a usable answer ({last_error}). Retry the request.",
        retryable=True,
    )


def _strip_fence(content: str | None) -> str:
    content = (content or "").strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[-1].rsplit("```", 1)[0]
    return content
