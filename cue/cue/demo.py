"""Replay a project through the four specialists over MCP.

    python -m cue.demo alpha

This plays the part of Amber. It starts the Cue server on a private copy of a
project file, calls the tools over HTTP as any agent would, and feeds supplier
replies in one at a time. Amber's side of the contract is kept here on purpose:
it stores each reply as a message and a source, publishes the claims
`read_evidence` returns, and bumps the evidence revision. Cue itself never
writes anything.
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import httpx

from cue.config import CUE_DIR

HEADERS = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}


class ToolError(Exception):
    def __init__(self, error: dict[str, Any]) -> None:
        super().__init__(error.get("message", "tool error"))
        self.error = error


class MiniAmber:
    """The smallest caller that respects the contract: it owns project state, Cue only reads it."""

    def __init__(self, project_id: str, url: str, token: str, data_dir: Path) -> None:
        self.project_id, self.url, self.token = project_id, url, token
        self.path = data_dir / f"{project_id}.json"
        self.calls: list[dict[str, Any]] = []

    # -- project state (Amber's job) ------------------------------------
    def state(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self, state: dict[str, Any]) -> None:
        self.path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")

    def receive_reply(self, as_of: str, text: str, client_message_id: str) -> str:
        """Advance the project clock, save the message and its source, bump the revision."""
        state = self.state()
        message_id, source_id = f"msg-{client_message_id}", f"src-{client_message_id}"
        state["project"]["as_of"] = as_of
        state["messages"].append({
            "id": message_id, "project_id": self.project_id, "role": "supplier", "text": text,
            "created_at": as_of, "run_id": None, "source_ids": [source_id],
        })
        state["sources"].append({
            "id": source_id, "project_id": self.project_id,
            "locator": {"kind": "message", "message_id": message_id, "excerpt": text},
        })
        state["project"]["evidence_revision"] += 1
        self._save(state)
        return source_id

    def publish_claims(self, claims: list[dict[str, Any]]) -> None:
        """File each claim under its unit; a claim with no resolved unit is kept at project level."""
        if not claims:
            return
        state = self.state()
        by_id = {e["id"]: e for e in state["equipment"]}
        for claim in claims:
            home = by_id.get(claim.get("equipment_id"))
            (home["claims"] if home else state.setdefault("claims", [])).append(claim)
        state["project"]["evidence_revision"] += 1
        self._save(state)

    # -- tool calls (any MCP client can do the same) ---------------------
    def call(self, tool: str, **arguments: Any) -> dict[str, Any]:
        body = {"jsonrpc": "2.0", "id": len(self.calls) + 1, "method": "tools/call",
                "params": {"name": tool, "arguments": {"project_id": self.project_id, **arguments}}}
        started = time.monotonic()
        response = httpx.post(self.url, json=body, headers={**HEADERS, "Authorization": f"Bearer {self.token}"}, timeout=90)
        elapsed = round((time.monotonic() - started) * 1000)
        response.raise_for_status()
        result = response.json()["result"]
        self.calls.append({"tool": tool, "ms": elapsed, "is_error": bool(result.get("isError"))})
        if result.get("isError"):
            raise ToolError(json.loads(result["content"][0]["text"]))
        return result["structuredContent"]

    def assess(self) -> dict[str, Any]:
        """Rank, forecast every unit, and plan an action for every open finding."""
        project = self.state()["project"]
        ranked = self.call("rank_risks", as_of=project["as_of"])
        revision = ranked["evidence_revision"]
        forecasts = {
            e["id"]: self.call("forecast_delivery", equipment_id=e["id"], as_of=project["as_of"])
            for e in self.state()["equipment"]
        }
        plans = {
            f["id"]: self.call("plan_next_ask", finding_id=f["id"], evidence_revision=revision)
            for f in ranked["findings"]
        }
        return {"as_of": project["as_of"], "revision": revision, "findings": ranked["findings"], "forecasts": forecasts, "plans": plans}


def start_server(data_dir: Path, token: str, port: int | None = None) -> tuple[subprocess.Popen, str]:
    if port is None:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
    env = {**os.environ, "CUE_STORE": "file", "CUE_DATA_DIR": str(data_dir), "CUE_SERVICE_TOKEN": token,
           "CUE_HOST": "127.0.0.1", "CUE_PORT": str(port), "CUE_AUTH": "on"}
    process = subprocess.Popen([sys.executable, "-m", "cue"], cwd=CUE_DIR, env=env,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            if httpx.get(f"{base}/health", timeout=1).status_code == 200:
                return process, f"{base}/mcp"
        except httpx.HTTPError:
            time.sleep(0.1)
    process.terminate()
    raise RuntimeError("The Cue server did not start.")


def _show(title: str, result: dict[str, Any], closed: dict[str, dict[str, Any]] | None = None) -> None:
    print(f"\n=== {title}  (project clock {result['as_of']}, evidence revision {result['revision']})")
    for unit, fc in result["forecasts"].items():
        window = f"{fc['earliest']} .. {fc['latest']}" if fc["earliest"] else "no arrival window"
        print(f"  forecast {unit}: {fc['status']} | {window} | confidence {fc['confidence']}"
              + (f" | missing: {'; '.join(fc['missing_inputs'])}" if fc["missing_inputs"] else ""))
    if not result["findings"]:
        print("  no open findings")
    for finding in result["findings"]:
        plan = result["plans"][finding["id"]]
        print(f"  #{finding['rank']} {finding['id']}  (decide by {finding['decision_deadline']}, confidence {finding['confidence']})")
        print(f"      why:    {finding['reason']}")
        print(f"      action: {plan['action']}" + (f" -> {plan['recipient_id']}" if plan["recipient_id"] else "")
              + (f" | review: {plan['review_reason']}" if plan["review_reason"] else ""))
        if plan["draft"]:
            print(f"      draft:  {plan['draft']}")
        print(f"      cites:  {', '.join(plan['source_ids'])}")
    for finding_id, plan in (closed or {}).items():
        print(f"  settled {finding_id}: {plan['action']} | {plan['confidence_reason']} | cites {', '.join(plan['source_ids'])}")


def run(project_id: str, replies_path: Path | None, quiet: bool = False) -> list[dict[str, Any]]:
    source = CUE_DIR / "data" / "projects" / f"{project_id}.json"
    replies_path = replies_path or CUE_DIR / "data" / "replays" / f"{project_id}.json"
    replies = json.loads(replies_path.read_text(encoding="utf-8")) if replies_path.is_file() else []
    token = secrets.token_urlsafe(24)
    steps: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="cue-demo-") as tmp:
        work = Path(tmp)
        shutil.copy(source, work / f"{project_id}.json")
        process, url = start_server(work, token)
        try:
            amber = MiniAmber(project_id, url, token, work)
            result = amber.assess()
            steps.append({"step": "opening", **result})
            if not quiet:
                _show("Opening state", result)
            open_before = {f["id"] for f in result["findings"]}
            for entry in replies:
                reply = entry["reply"]
                source_id = amber.receive_reply(entry["as_of"], reply["text"], reply["client_message_id"])
                try:
                    read = amber.call("read_evidence", source_ids=[source_id])
                except ToolError as exc:
                    # Reading a new reply needs Portkey configured. Without it the tool
                    # reports that; it does not guess. Stop the replay here.
                    print(f"\n>>> supplier reply: {reply['text']}")
                    print(f"    read_evidence returned {exc.error['code']}: {exc.error['message']}")
                    print("    Set PORTKEY_API_KEY and PORTKEY_AGENTS_CONFIG_ID (or PORTKEY_EVIDENCE_CONFIG_ID) in .env to replay supplier replies.")
                    break
                amber.publish_claims(read["claims"])
                result = amber.assess()
                gone = open_before - {f["id"] for f in result["findings"]}
                closed = {g: amber.call("plan_next_ask", finding_id=g, evidence_revision=result["revision"]) for g in sorted(gone)}
                open_before = {f["id"] for f in result["findings"]}
                steps.append({"step": reply["client_message_id"], "reply": reply["text"], "read": read, "settled": closed, **result})
                if not quiet:
                    print(f"\n>>> supplier reply: {reply['text']}")
                    for claim in read["claims"]:
                        print(f"    claim: {claim['subject']} = {claim['value']} [{claim['qualifier']}] unit={claim['equipment_id']}"
                              + (f" condition={claim['condition']}" if claim["condition"] else "")
                              + (f" REVIEW: {claim['review_reason']}" if claim["review_reason"] else ""))
                    for line in read["ambiguities"]:
                        print(f"    unclear: {line}")
                    _show(f"After {reply['client_message_id']}", result, closed)
            if not quiet:
                slowest = max(amber.calls, key=lambda c: c["ms"])
                print(f"\n{len(amber.calls)} tool calls over MCP; slowest {slowest['tool']} at {slowest['ms']} ms.")
        finally:
            process.terminate()
    return steps


def main() -> None:
    parser = argparse.ArgumentParser(description="Replay a project through the Cue specialists over MCP.")
    parser.add_argument("project", nargs="?", default="alpha")
    parser.add_argument("--replies", type=Path, default=None, help="JSON file of timed supplier replies")
    parser.add_argument("--json", type=Path, default=None, help="write every tool result to this file")
    args = parser.parse_args()
    steps = run(args.project, args.replies)
    if args.json:
        args.json.write_text(json.dumps(steps, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
