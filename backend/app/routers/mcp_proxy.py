"""Forward /mcp requests on the main API host to the Cue MCP server."""

from __future__ import annotations

import httpx
from fastapi import APIRouter, Request, Response
from fastapi.responses import JSONResponse

from app.config import get_settings

router = APIRouter(tags=["mcp"])

_FORWARD_REQ_HEADERS = ("authorization", "content-type", "accept", "mcp-session-id", "last-event-id")
_FORWARD_RESP_HEADERS = ("content-type", "www-authenticate", "mcp-session-id")


@router.api_route("/mcp", methods=["GET", "POST", "DELETE"])
async def proxy_mcp(request: Request) -> Response:
    """Expose Streamable HTTP MCP at /mcp on port 8000 per the Python service contract."""
    settings = get_settings()
    headers = {k: v for k in _FORWARD_REQ_HEADERS if (v := request.headers.get(k)) is not None}
    body = await request.body()
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            upstream = await client.request(
                method=request.method,
                url=settings.cue_mcp_url,
                headers=headers,
                content=body,
            )
    except httpx.HTTPError as exc:
        return JSONResponse(
            status_code=503,
            content={
                "code": "temporarily_unavailable",
                "message": f"Cue MCP server is unreachable: {exc}",
                "field_errors": [],
                "retryable": True,
                "request_id": "mcp-proxy",
            },
        )

    resp_headers = {k: v for k in _FORWARD_RESP_HEADERS if (v := upstream.headers.get(k)) is not None}
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=resp_headers,
        media_type=upstream.headers.get("content-type"),
    )
