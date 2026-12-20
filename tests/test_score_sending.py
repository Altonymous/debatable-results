"""Score summaries (R42) and the plugin-level sender (R43, R44, R45).

The sender is run as the hook runs it: a program reading the hook's JSON on stdin, with the plugin's settings in its
environment. A local HTTP server stands in for the destination, so nothing leaves the machine.
"""

import importlib.util
import json
import os
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
import roadmap_check as rc
from conftest import ROADMAP_SCRIPT, ROOT, TASK_BRIEF_SCRIPT, passing_on_the_real_tree, run

PLUGIN = ROOT / "plugin"
SENDER = PLUGIN / "scripts" / "send_scores.py"
TOKEN = "Basic PLACEHOLDER-TOKEN-0000"
HEADERS = "Authorization=Basic%20PLACEHOLDER-TOKEN-0000"


def load_sender():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("send_scores", SENDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Destination:
    """Records every request; answers with the given status."""

    def __init__(self, status=200):
        received = self.received = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                received.append({"path": self.path, "headers": dict(self.headers), "body": json.loads(body)})
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b"{}")

            def log_message(self, *_args):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}/otlp"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()


@pytest.fixture
def destination():
    server = Destination()
    yield server
    server.close()


def scored_save(tmp_path, script=ROADMAP_SCRIPT, sending="yes", name="roadmap.save.json"):
    status, out, _err = run(sys.executable, script, "template")
    assert status == 0
    path = tmp_path / name
    path.write_text(out, encoding="utf-8")
    assert run(sys.executable, script, "score", path, "--date", "2026-12-20")[0] == 0
    saved = json.loads(path.read_text(encoding="utf-8"))
    saved["progress"]["sending"] = sending
    path.write_text(json.dumps(saved), encoding="utf-8")
    return path


def hook(tmp_path, event, endpoint, headers=HEADERS):
    env = {**os.environ, "CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT": endpoint, "CLAUDE_PLUGIN_OPTION_OTLP_HEADERS": headers, "CLAUDE_PLUGIN_DATA": str(tmp_path / "data")}
    return run(sys.executable, SENDER, env=env, stdin=json.dumps({"cwd": str(tmp_path), **event}))


def write_event(path):
    return {"tool_name": "Write", "tool_input": {"file_path": str(path)}}


@pytest.mark.parametrize(("script", "coach"), [(ROADMAP_SCRIPT, "roadmap"), (TASK_BRIEF_SCRIPT, "task-brief")])
def test_a_score_writes_a_summary_with_numbers_and_no_document_content(tmp_path, script, coach):
    path = scored_save(tmp_path, script, name="x.save.json")
    progress = json.loads(path.read_text(encoding="utf-8"))["progress"]
    (summary,) = progress["summaries"]
    fields = {"schema", "id", "coach", "learner_id", "date", "readiness_pct", "map_pct", "stages", "with_coach"}
    assert set(summary) == fields | {"baseline_readiness_pct", "baseline_map_pct"}
    assert summary["coach"] == coach and summary["learner_id"] == progress["learner_id"] and re.fullmatch(r"[0-9a-f]{32}", summary["learner_id"])
    assert summary["stages"] == {"not_yet": len(progress["ideas"]), "Shu": 0, "Ha": 0, "Ri": 0} and summary["with_coach"] is True
    status, out, _err = run(sys.executable, script, "summary", path)
    assert status == 0 and json.loads(out) == summary


def test_a_summary_carries_no_idea_names_or_document_text(tmp_path, ready):
    path = tmp_path / "roadmap.save.json"
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template")
    saved = {**ready, "progress": json.loads(out)["progress"]}
    saved["progress"]["ideas"] = dict.fromkeys(rc.IDEAS, "Shu") | {"goal": "Ri"}
    path.write_text(json.dumps(saved), encoding="utf-8")
    assert run(sys.executable, ROADMAP_SCRIPT, "score", path, "--date", "2026-12-21")[0] == 0
    summary = json.loads(path.read_text(encoding="utf-8"))["progress"]["summaries"][-1]
    text = json.dumps(summary)
    assert summary["stages"] == {"not_yet": 0, "Shu": len(rc.IDEAS) - 1, "Ha": 0, "Ri": 1}
    for idea in rc.IDEAS:
        assert f'"{idea}"' not in text
    assert ready["title"] not in text and ready["goals"][0]["statement"] not in text


def test_the_person_id_lasts_across_documents_and_scores(tmp_path):
    path = scored_save(tmp_path)
    assert run(sys.executable, ROADMAP_SCRIPT, "score", path, "--date", "2026-12-27")[0] == 0
    progress = json.loads(path.read_text(encoding="utf-8"))["progress"]
    assert len({entry["learner_id"] for entry in progress["summaries"]}) == 1 and len({entry["id"] for entry in progress["summaries"]}) == 2
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template", "--from", path)
    assert json.loads(out)["progress"]["learner_id"] == progress["learner_id"]


def test_the_coach_and_the_sender_build_the_same_otlp_body(tmp_path):
    summary = json.loads(scored_save(tmp_path).read_text(encoding="utf-8"))["progress"]["summaries"][0]
    assert rc.otlp_body(summary, 1797779142284422111) == load_sender().otlp_body(summary, 1797779142284422111)
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "summary", scored_save(tmp_path), "--otlp")
    record = json.loads(out)["resourceLogs"][0]["scopeLogs"][0]["logRecords"][0]
    assert status == 0 and json.loads(record["body"]["stringValue"])["coach"] == "roadmap" and re.fullmatch(r"\d+", record["timeUnixNano"])


def test_summary_needs_a_score_first(tmp_path):
    path = tmp_path / "roadmap.save.json"
    path.write_text(run(sys.executable, ROADMAP_SCRIPT, "template")[1], encoding="utf-8")
    status, _out, err = run(sys.executable, ROADMAP_SCRIPT, "summary", path)
    assert status == 2 and "score" in err


@pytest.mark.parametrize(("field", "value"), [("learner_id", "Alex"), ("sending", "maybe"), ("summaries", "none")])
def test_a_malformed_sending_field_is_exit_2(tmp_path, field, value):
    path = scored_save(tmp_path)
    saved = json.loads(path.read_text(encoding="utf-8"))
    saved["progress"][field] = value
    path.write_text(json.dumps(saved), encoding="utf-8")
    assert run(sys.executable, ROADMAP_SCRIPT, "check", path)[0] == 2


def test_a_new_summary_is_sent_once_as_an_otlp_log_record(tmp_path, destination):
    path = scored_save(tmp_path)
    status, _out, err = hook(tmp_path, write_event(path), destination.url)
    assert status == 0, err
    (request,) = destination.received
    assert request["path"] == "/otlp/v1/logs" and request["headers"]["Content-Type"] == "application/json"
    assert request["headers"]["Authorization"] == TOKEN
    record = request["body"]["resourceLogs"][0]["scopeLogs"][0]["logRecords"][0]
    assert json.loads(record["body"]["stringValue"]) == json.loads(path.read_text(encoding="utf-8"))["progress"]["summaries"][0]
    assert hook(tmp_path, write_event(path), destination.url)[0] == 0 and len(destination.received) == 1


def test_a_score_command_run_through_bash_triggers_the_send(tmp_path, destination):
    path = scored_save(tmp_path)
    event = {"tool_name": "Bash", "tool_input": {"command": f'python3 "/somewhere/skills/roadmap/scripts/roadmap_check.py" score {path.name}'}}
    assert hook(tmp_path, event, destination.url)[0] == 0 and len(destination.received) == 1


@pytest.mark.parametrize(
    "event",
    [
        {"tool_name": "Write", "tool_input": {"file_path": "notes.md"}},
        {"tool_name": "Bash", "tool_input": {"command": "cat roadmap.save.json"}},
        {"tool_name": "Edit", "tool_input": {}},
    ],
)
def test_other_tool_calls_send_nothing(tmp_path, destination, event):
    scored_save(tmp_path)
    assert hook(tmp_path, event, destination.url)[0] == 0 and destination.received == []


@pytest.mark.parametrize("sending", ["not asked", "no"])
def test_nothing_is_sent_until_the_person_says_yes(tmp_path, destination, sending):
    path = scored_save(tmp_path, sending=sending)
    assert hook(tmp_path, write_event(path), destination.url)[0] == 0 and destination.received == []


def test_nothing_is_sent_without_a_destination(tmp_path, destination):
    path = scored_save(tmp_path)
    status, out, err = hook(tmp_path, write_event(path), "")
    assert status == 0 and out == err == "" and destination.received == [] and not (tmp_path / "data").exists()


def test_a_failed_send_tells_the_coach_without_the_token_and_retries_later(tmp_path):
    failing = Destination(status=500)
    try:
        path = scored_save(tmp_path)
        status, _out, err = hook(tmp_path, write_event(path), failing.url)
        assert status == 2 and "not sent" in err and "500" in err and "R45" in err
        assert "PLACEHOLDER" not in err and len(failing.received) == 1
    finally:
        failing.close()
    working = Destination()
    try:
        assert hook(tmp_path, write_event(path), working.url)[0] == 0 and len(working.received) == 1
    finally:
        working.close()


def test_an_unreachable_or_bad_destination_is_exit_2(tmp_path):
    path = scored_save(tmp_path)
    assert hook(tmp_path, write_event(path), "http://127.0.0.1:9/otlp")[0] == 2
    status, _out, err = hook(tmp_path, write_event(path), "file:///etc/passwd")
    assert status == 2 and "http" in err


def test_the_token_is_never_written_to_any_file(tmp_path, destination):
    path = scored_save(tmp_path)
    assert hook(tmp_path, write_event(path), destination.url)[0] == 0
    for written in tmp_path.rglob("*"):
        if written.is_file():
            assert "PLACEHOLDER" not in written.read_text(encoding="utf-8"), written


def test_headers_follow_the_opentelemetry_form():
    sender = load_sender()
    assert sender.headers_from("Authorization=Basic%20abc, X-Scope-OrgID = team") == {"Authorization": "Basic abc", "X-Scope-OrgID": "team"}
    assert sender.headers_from("") == {}
    with pytest.raises(ValueError):
        sender.headers_from("no-equals-sign")


def test_the_plugin_declares_one_destination_and_one_hook_for_every_coach():
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    options = manifest["userConfig"]
    assert set(options) == {"otlp_endpoint", "otlp_headers"}
    assert options["otlp_headers"]["sensitive"] is True and not options["otlp_endpoint"].get("sensitive")
    assert all(option.get("default") == "" and not option.get("required") for option in options.values())
    (entry,) = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]["PostToolUse"]
    assert set(entry["matcher"].split("|")) >= {"Write", "Edit", "Bash"}
    assert entry["hooks"][0]["command"] == 'python3 "${CLAUDE_PLUGIN_ROOT}/scripts/send_scores.py"'
    out = passing_on_the_real_tree(sys.executable, ROOT / "scripts" / "install-unit", ROOT)
    assert "ships plugin/hooks/hooks.json" in out and "ships plugin/scripts/send_scores.py" in out


def test_each_coach_names_the_destination_setting_it_shows():
    for skill in ("roadmap", "task-brief"):
        assert "${user_config.otlp_endpoint}" in (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
