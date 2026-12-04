"""Streamable HTTP MCP server for the four Cue specialists.

Stateless and JSON-only: every POST is authenticated and answered on its own,
so a plain JSON-RPC `tools/call` works as well as a full MCP SDK session.
"""

from __future__ import annotations

import json
import logging
import time
import uuid

import anyio
import mcp.types as types
from mcp.server.lowlevel import Server
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse
from starlette.routing import Route

from cue import __version__, llm
from cue.config import get_settings
from cue.errors import CueError
from cue.store import Scope
from cue.tools import _store, contract, run_tool

log = logging.getLogger("cue")


async def _list_tools(_ctx, _params) -> types.ListToolsResult:
    return types.ListToolsResult(
        tools=[
            types.Tool(
                name=tool["name"],
                description=tool["description"],
                input_schema=tool["inputSchema"],
                output_schema=tool["outputSchema"],
                annotations=types.ToolAnnotations(read_only_hint=True, destructive_hint=False),
            )
            for tool in contract().values()
        ]
    )


async def _call_tool(ctx, params) -> types.CallToolResult:
    request_id = f"req-{uuid.uuid4().hex[:12]}"
    scope = ctx.request.scope.get("cue_scope") if ctx.request is not None else None
    started = time.monotonic()
    outcome = "ok"
    try:
        if scope is None:
            raise CueError("not_found", "The requested object was not found in this project.")
        output = await anyio.to_thread.run_sync(run_tool, params.name, params.arguments or {}, scope, request_id)
        result = types.CallToolResult(
            content=[types.TextContent(type="text", text=json.dumps(output, ensure_ascii=False))],
            structured_content=output,
        )
    except CueError as exc:
        outcome = exc.code
        result = _error(exc, request_id)
    except Exception:  # noqa: BLE001 - a tool must answer, never crash the transport
        log.exception("tool %s failed", params.name)
        outcome = "internal_error"
        result = _error(CueError("internal_error", "The specialist failed unexpectedly. Retry the request.", retryable=True), request_id)
    llm.log_usage({
        "kind": "tool", "tool": params.name, "trace_id": request_id,
        "duration_ms": round((time.monotonic() - started) * 1000), "outcome": outcome,
    })
    return result


def _error(exc: CueError, request_id: str) -> types.CallToolResult:
    body = exc.to_api_error(request_id)
    return types.CallToolResult(content=[types.TextContent(type="text", text=json.dumps(body))], is_error=True)


class BearerAuth:
    """Resolve the bearer token to a project scope on every request, before MCP handling."""

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http" or not scope["path"].rstrip("/").endswith("/mcp"):
            await self.app(scope, receive, send)
            return
        settings = get_settings()
        header = dict(scope["headers"]).get(b"authorization", b"").decode("latin-1")
        token = header[7:].strip() if header.lower().startswith("bearer ") else ""
        resolved: Scope | None = None
        if token:
            try:
                resolved = await anyio.to_thread.run_sync(_store().resolve_token, token)
            except CueError as exc:
                response = JSONResponse(exc.to_api_error("auth"), status_code=503)
                await response(scope, receive, send)
                return
        elif not settings.auth_required:
            resolved = Scope(None)  # CUE_AUTH=off: local development only
        if resolved is None:
            response = JSONResponse(
                {"code": "session_expired", "message": "A valid project bearer token is required.",
                 "field_errors": [], "retryable": False, "request_id": "auth"},
                status_code=401,
                headers={"WWW-Authenticate": "Bearer"},
            )
            await response(scope, receive, send)
            return
        scope["cue_scope"] = resolved
        await self.app(scope, receive, send)


async def _health(_request) -> JSONResponse:
    settings = get_settings()
    return JSONResponse({
        "status": "ok", "version": __version__, "store": settings.store,
        "auth": "required" if settings.auth_required else "off",
        "models": {task: [t.label for t in llm.targets_for(task)] for task in ("evidence", "wording")},
    })


def build_app():
    settings = get_settings()
    server = Server(
        "amber-cue",
        version=__version__,
        instructions="Four read-only procurement specialists: read_evidence, forecast_delivery, rank_risks, plan_next_ask.",
        on_list_tools=_list_tools,
        on_call_tool=_call_tool,
    )
    if settings.allowed_hosts:
        security = TransportSecuritySettings(
            enable_dns_rebinding_protection=True,
            allowed_hosts=list(settings.allowed_hosts),
            allowed_origins=[f"http://{h}" for h in settings.allowed_hosts] + [f"https://{h}" for h in settings.allowed_hosts],
        )
    elif settings.host in ("127.0.0.1", "localhost", "::1"):
        security = None  # the SDK applies its loopback-only default
    else:
        security = TransportSecuritySettings(enable_dns_rebinding_protection=False)
    inner = server.streamable_http_app(
        json_response=True,
        stateless_http=True,
        host=settings.host,
        transport_security=security,
        custom_starlette_routes=[Route("/health", _health)],
    )
    return BearerAuth(inner)


app = build_app()
