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
        *,
        current_evidence_revision: int | None = None,
        field_errors: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable
        self.current_evidence_revision = current_evidence_revision
        self.field_errors = field_errors or []


def _parse_mcp_body(resp: httpx.Response) -> dict[str, Any]:
    content_type = resp.headers.get("content-type", "")
    if "text/event-stream" in content_type:
        for line in resp.text.splitlines():
            if line.startswith("data:"):
                raw = line[5:].strip()
                if raw:
                    return json.loads(raw)
        raise ValueError("Empty SSE response from Cue MCP server.")
    return resp.json()


def call_cue_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    bearer_token: str | None = None,
    timeout_seconds: float = 45.0,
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

    body = _parse_mcp_body(resp)
    if "error" in body:
        err = body["error"]
        raise McpClientError(
            code="temporarily_unavailable",
            message=err.get("message", "Cue MCP JSON-RPC error."),
            retryable=False,
        )

    result = body.get("result", {})
    if result.get("isError"):
        detail: dict[str, Any] = {}
        content = result.get("content") or []
        if content and isinstance(content[0], dict) and isinstance(content[0].get("text"), str):
            try:
                parsed = json.loads(content[0]["text"])
                if isinstance(parsed, dict):
                    detail = parsed
            except ValueError:
                detail = {"message": content[0]["text"]}
        raise McpClientError(
            code=str(detail.get("code") or "temporarily_unavailable"),
            message=str(detail.get("message") or "Cue tool returned a domain error."),
            retryable=bool(detail.get("retryable", False)),
            current_evidence_revision=detail.get("current_evidence_revision"),
            field_errors=detail.get("field_errors"),
        )

    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        return structured
    return result
