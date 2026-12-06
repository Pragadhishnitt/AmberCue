"""The MCP server over HTTP: tool listing, plain JSON-RPC calls, bearer tokens and project scope."""

import json
import os
import shutil
from pathlib import Path

import anyio
import pytest
from starlette.testclient import TestClient

from conftest import CUE_DIR
from cue.demo import HEADERS, start_server
from cue.store import hash_token
from cue.tools import contract

DATA_DIR = Path(os.environ["CUE_DATA_DIR"])
SERVICE = {"Authorization": "Bearer test-service-token"}
AS_OF = "2026-12-01T09:00:00+05:30"


@pytest.fixture(scope="module")
def client():
    from cue.server import app

    (DATA_DIR / "tokens.json").write_text(json.dumps({
        hash_token("alpha-token"): {"project_id": "alpha", "revoked": False},
        hash_token("old-token"): {"project_id": "alpha", "revoked": True},
    }))
    # The SDK only accepts loopback Host headers by default (DNS-rebinding protection).
    with TestClient(app, base_url="http://localhost:8001") as test_client:
        yield test_client


def rpc(client, method, params=None, headers=SERVICE):
    body = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
    return client.post("/mcp", json=body, headers={**HEADERS, **headers})


def call(client, tool, headers=SERVICE, **arguments):
    response = rpc(client, "tools/call", {"name": tool, "arguments": arguments}, headers)
    assert response.status_code == 200, response.text
    return response.json()["result"]


def test_health_names_the_models(client):
    body = client.get("/health").json()
    assert body["status"] == "ok" and body["auth"] == "required"
    assert set(body["models"]) == {"evidence", "wording"}


def test_provider_routing_and_model_resolution(monkeypatch):
    from cue import llm

    for var in (
        "GOOGLE_API_KEY", "GOOGLE_MODEL", "GROQ_API_KEY", "GROQ_MODEL",
        *(f"GOOGLE_API_KEY_{i}" for i in range(1, 6)),
        *(f"GROQ_API_KEY_{i}" for i in range(1, 6)),
    ):
        monkeypatch.delenv(var, raising=False)

    assert not llm.configured("evidence")
    assert not llm.configured("ingestion")

    monkeypatch.setenv("GROQ_API_KEY_1", "gsk-test-1")
    monkeypatch.setenv("GOOGLE_API_KEY_1", "goog-test-1")
    monkeypatch.setenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    monkeypatch.setenv("GOOGLE_MODEL", "gemini-2.5-flash")

    assert llm.configured("evidence")
    assert llm.configured("wording")
    assert llm.configured("ingestion")

    ev = llm.targets_for("evidence")[0]
    wd = llm.targets_for("wording")[0]
    ing = llm.targets_for("ingestion")[0]
    assert (ev.provider, ev.model) == ("groq", "llama-3.3-70b-versatile")
    assert (wd.provider, wd.model) == ("groq", "llama-3.3-70b-versatile")
    assert (ing.provider, ing.model) == ("google", "gemini-2.5-flash")


def test_chat_json_falls_back_across_api_keys_on_quota(monkeypatch):
    import httpx
    from cue import llm

    for var in ("GROQ_API_KEY", *(f"GROQ_API_KEY_{i}" for i in range(1, 6))):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("GROQ_API_KEY_1", "gsk-exhausted")
    monkeypatch.setenv("GROQ_API_KEY_2", "gsk-working")
    monkeypatch.setenv("GROQ_MODEL", "openai/gpt-oss-120b")

    seen_auths: list[str] = []

    def fake_post(url, *, headers, json, timeout):  # noqa: ARG001
        seen_auths.append(headers["Authorization"])
        if headers["Authorization"] == "Bearer gsk-exhausted":
            return httpx.Response(429, json={"error": {"message": "rate_limit_exceeded"}})
        return httpx.Response(
            200,
            json={
                "model": "openai/gpt-oss-120b",
                "choices": [{"message": {"content": "{\"ok\": true}"}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 5},
            },
        )

    monkeypatch.setattr(httpx, "post", fake_post)
    result = llm.chat_json("evidence", "sys", "usr", trace_id="trace-fb", tool="read_evidence")
    assert result == {"ok": True}
    assert seen_auths == ["Bearer gsk-exhausted", "Bearer gsk-working"]


def test_tool_list_is_the_published_contract(client):
    tools = {t["name"]: t for t in rpc(client, "tools/list").json()["result"]["tools"]}
    assert set(tools) == {"read_evidence", "forecast_delivery", "rank_risks", "plan_next_ask"}
    for name, published in contract().items():
        assert tools[name]["inputSchema"] == published["inputSchema"]
        assert tools[name]["outputSchema"] == published["outputSchema"]


def test_bundled_contract_matches_the_team_contract():
    team = CUE_DIR.parent / "amber-cue-contracts" / "mcp-tools.v1.json"
    if not team.is_file():
        pytest.skip("team contract folder not present")
    assert json.loads(team.read_text()) == json.loads((CUE_DIR / "cue" / "contract" / "mcp-tools.v1.json").read_text())


def test_plain_json_rpc_call_without_a_handshake(client):
    result = call(client, "rank_risks", project_id="alpha", as_of=AS_OF)
    assert not result.get("isError")
    structured = result["structuredContent"]
    assert structured["findings"][0]["id"] == "ch-01-crane-lift-arrival"
    # The text block carries the same JSON for clients that do not read structuredContent.
    assert json.loads(result["content"][0]["text"]) == structured


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}, {"Authorization": "Bearer old-token"},
                                     {"Authorization": "Basic dGVzdA=="}])
def test_missing_wrong_or_revoked_token_is_401(client, headers):
    response = rpc(client, "tools/call", {"name": "rank_risks", "arguments": {"project_id": "alpha", "as_of": AS_OF}}, headers)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json()["code"] == "session_expired"


def test_project_token_reads_its_own_project_only(client):
    own = call(client, "rank_risks", {"Authorization": "Bearer alpha-token"}, project_id="alpha", as_of=AS_OF)
    assert not own.get("isError")

    other = call(client, "rank_risks", {"Authorization": "Bearer alpha-token"}, project_id="beta", as_of=AS_OF)
    missing = call(client, "rank_risks", {"Authorization": "Bearer alpha-token"}, project_id="nowhere", as_of=AS_OF)
    for result in (other, missing):
        assert result["isError"] is True and "structuredContent" not in result
    # Another project and a project that does not exist are indistinguishable.
    strip = lambda r: {k: v for k, v in json.loads(r["content"][0]["text"]).items() if k != "request_id"}  # noqa: E731
    assert strip(other) == strip(missing) and strip(other)["code"] == "not_found"


def test_domain_error_is_a_tool_error_with_an_api_error_body(client):
    result = call(client, "plan_next_ask", project_id="alpha", finding_id="ch-01-crane-lift-arrival", evidence_revision=0)
    assert result["isError"] is True
    error = json.loads(result["content"][0]["text"])
    assert error["code"] == "evidence_changed" and error["current_evidence_revision"] == 7
    assert error["request_id"].startswith("req-") and error["retryable"] is False


def test_unknown_tool_is_refused(client):
    result = call(client, "delete_project", project_id="alpha")
    assert result["isError"] is True


def test_mcp_sdk_client_session(tmp_path):
    """A stock MCP client: initialize, list tools, call one, against a real server process."""
    import httpx2
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    shutil.copy(CUE_DIR / "data" / "projects" / "gamma.json", tmp_path / "gamma.json")
    process, url = start_server(tmp_path, "sdk-token")

    async def session() -> tuple[list[str], dict]:
        async with httpx2.AsyncClient(headers={"Authorization": "Bearer sdk-token"}) as http:
            async with streamable_http_client(url, http_client=http) as streams:
                async with ClientSession(streams[0], streams[1]) as mcp_session:
                    await mcp_session.initialize()
                    names = [t.name for t in (await mcp_session.list_tools()).tools]
                    result = await mcp_session.call_tool("forecast_delivery", {
                        "project_id": "gamma", "equipment_id": "UPS-B1", "as_of": "2027-01-11T08:00:00+04:00"})
                    return names, result.structured_content

    try:
        names, forecast = anyio.run(session)
    finally:
        process.terminate()
    assert sorted(names) == ["forecast_delivery", "plan_next_ask", "rank_risks", "read_evidence"]
    assert forecast["status"] == "estimated" and forecast["source_ids"]
