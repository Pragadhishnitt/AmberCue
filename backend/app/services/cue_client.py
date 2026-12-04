from typing import Any

import httpx

from app.config import get_settings


class McpClientError(Exception):
    def __init__(self, code: str, message: str, retryable: bool = True) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.retryable = retryable


def call_cue_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    bearer_token: str | None = None,
    timeout_seconds: float = 15.0,
) -> dict[str, Any]:
    """Call a Cue specialist tool over Streamable HTTP JSON-RPC at CUE_MCP_URL."""
    settings = get_settings()
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if bearer_token:
        headers["Authorization"] = f"Bearer {bearer_token}"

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
        raise McpClientError(
            code="temporarily_unavailable",
            message="Cue tool returned a domain error.",
            retryable=False,
        )

    structured = result.get("structuredContent")
    if isinstance(structured, dict):
        return structured
    return result
