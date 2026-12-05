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


def test_portkey_config_resolution_prefers_task_specific_then_agents_fallback(monkeypatch):
    from cue import llm

    for var in (
        "PORTKEY_API_KEY", "PORTKEY_AGENTS_CONFIG_ID", "PORTKEY_DOCUMENTS_CONFIG_ID",
        "PORTKEY_EVIDENCE_CONFIG_ID", "PORTKEY_WORDING_CONFIG_ID", "PORTKEY_INGESTION_CONFIG_ID",
        "PORTKEY_EVIDENCE_REQUEST_MODEL", "PORTKEY_CONFIG_ID",
    ):
        monkeypatch.delenv(var, raising=False)

    monkeypatch.setenv("PORTKEY_API_KEY", "pk-test")
    monkeypatch.setenv("PORTKEY_AGENTS_CONFIG_ID", "pc-agents-1")
    monkeypatch.setenv("PORTKEY_DOCUMENTS_CONFIG_ID", "pc-docs-1")
    assert llm.configured("evidence")
    assert llm.targets_for("evidence")[0].config_id == "pc-agents-1"
    assert llm.targets_for("wording")[0].config_id == "pc-agents-1"
    assert llm.targets_for("ingestion")[0].config_id == "pc-docs-1"

    monkeypatch.setenv("PORTKEY_EVIDENCE_CONFIG_ID", "pc-ev-override")
    monkeypatch.setenv("PORTKEY_EVIDENCE_REQUEST_MODEL", "custom-model")
    ev_target = llm.targets_for("evidence")[0]
    assert ev_target.config_id == "pc-ev-override"
    assert ev_target.request_model == "custom-model"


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
