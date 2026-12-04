"""Tests run against private copies of the project files and never touch the network.

The language model is replaced by a scripted stand-in, so every test is
deterministic. `pytest -m live` runs the one test that calls real models.
"""

import dataclasses
import json
import os
import shutil
import tempfile
from pathlib import Path

CUE_DIR = Path(__file__).resolve().parents[1]
_WORK = Path(tempfile.mkdtemp(prefix="cue-tests-"))
shutil.copytree(CUE_DIR / "data" / "projects", _WORK / "projects")
os.environ.update({
    "CUE_STORE": "file",
    "CUE_DATA_DIR": str(_WORK / "projects"),
    "CUE_SERVICE_TOKEN": "test-service-token",
    "CUE_AUTH": "on",
    "CUE_USAGE_LOG": str(_WORK / "usage.jsonl"),
    "CUE_HOST": "127.0.0.1",
})

import pytest  # noqa: E402

from cue import llm  # noqa: E402
from cue.config import get_settings  # noqa: E402
from cue.demo import MiniAmber, ToolError  # noqa: E402
from cue.errors import CueError  # noqa: E402
from cue.store import FileStore, Scope  # noqa: E402
from cue.tools import run_tool  # noqa: E402


class FakeModel:
    """Stands in for the language model. Tests set what it should return for each task."""

    def __init__(self) -> None:
        self.evidence: dict | Exception = {"claims": []}
        self.wording: dict | Exception = CueError("model_unavailable", "offline", retryable=True)
        self.calls: list[tuple[str, str]] = []

    def __call__(self, task, system, user, *, trace_id, tool):
        self.calls.append((task, user))
        answer = self.evidence if task == "evidence" else self.wording
        if isinstance(answer, Exception):
            raise answer
        return answer


@pytest.fixture
def model(monkeypatch) -> FakeModel:
    fake = FakeModel()
    monkeypatch.setattr(llm, "chat_json", fake)
    return fake


class LocalAmber(MiniAmber):
    """MiniAmber that calls the tools in-process instead of over HTTP."""

    def __init__(self, project_id: str, data_dir: Path) -> None:
        super().__init__(project_id, "", "", data_dir)
        self.store = FileStore(dataclasses.replace(get_settings(), data_dir=data_dir))

    def call(self, tool: str, **arguments):
        try:
            return run_tool(tool, {"project_id": self.project_id, **arguments}, Scope(None), "req-test", store=self.store)
        except CueError as exc:
            raise ToolError(exc.to_api_error("req-test")) from exc

    def edit(self, change) -> None:
        state = self.state()
        change(state)
        self._save(state)


@pytest.fixture
def amber(tmp_path, model):
    def make(project_id: str) -> LocalAmber:
        shutil.copy(CUE_DIR / "data" / "projects" / f"{project_id}.json", tmp_path / f"{project_id}.json")
        return LocalAmber(project_id, tmp_path)

    return make


def claim(source_id: str, excerpt: str, kind: str, **extra) -> dict:
    """One model-style extracted statement."""
    return {"source_id": source_id, "excerpt": excerpt, "type": kind, "unit": None, "about": None, "date_text": None,
            "date_iso": None, "qualifier": "reported", "condition": None, "value": None, **extra}


def replay(amber: LocalAmber, model: FakeModel, name: str, scripted: dict) -> dict:
    """Feed one reply from the project's replay file, with the model's reading scripted by the test."""
    entries = json.loads((CUE_DIR / "data" / "replays" / f"{amber.project_id}.json").read_text())
    entry = next(e for e in entries if e["reply"]["client_message_id"] == name)
    source_id = amber.receive_reply(entry["as_of"], entry["reply"]["text"], name)
    model.evidence = {"claims": [claim(source_id, **item) for item in scripted["claims"]]}
    read = amber.call("read_evidence", source_ids=[source_id])
    amber.publish_claims(read["claims"])
    return {"read": read, **amber.assess()}
