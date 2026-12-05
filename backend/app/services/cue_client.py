import json
from typing import Any

import httpx

from app.config import get_settings


class McpClientError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        retryable: bool = True,
        current_evidence_revision: int | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable
        self.current_evidence_revision = current_evidence_revision


def call_cue_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    bearer_token: str | None = None,
    timeout_seconds: float = 30.0,
) -> dict[str, Any]:
    """Call a Cue specialist tool over Streamable HTTP JSON-RPC at CUE_MCP_URL."""
    settings = get_settings()
    token = bearer_token if bearer_token is not None else (settings.cue_service_token or None)
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments,
        },
    }

    try:
        with httpx.Client(timeout=timeout_seconds) as client:
            resp = client.post(settings.cue_mcp_url, json=payload, headers=headers)
    except httpx.HTTPError as exc:
        raise McpClientError(
            code="temporarily_unavailable",
            message=f"Cue MCP server is unreachable at {settings.cue_mcp_url}: {exc}",
            retryable=True,
        ) from exc

    if resp.status_code == 401:
        raise McpClientError(
            code="temporarily_unavailable",
            message="Cue MCP server rejected service authorization (401).",
            retryable=False,
        )
    if resp.status_code >= 400:
        raise McpClientError(
            code="temporarily_unavailable",
            message=f"Cue MCP server returned HTTP {resp.status_code}.",
            retryable=resp.status_code >= 500,
        )

    body = resp.json()
    if "error" in body:
        err = body["error"]
        raise McpClientError(
            code="temporarily_unavailable",
            message=err.get("message", "Cue MCP JSON-RPC error."),
            retryable=False,
        )

    result = body.get("result", {})
    if result.get("isError"):
        content = result.get("content") or []
        raw_text = content[0].get("text", "") if content and isinstance(content[0], dict) else ""
        try:
            err_json = json.loads(raw_text) if raw_text else {}
        except json.JSONDecodeError:
            err_json = {}
        raise McpClientError(
            code=err_json.get("code", "temporarily_unavailable"),
            message=err_json.get("message") or raw_text or "Cue tool returned a domain error.",
            retryable=bool(err_json.get("retryable", False)),
            current_evidence_revision=err_json.get("current_evidence_revision"),
        )

    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        return structured
    return result
