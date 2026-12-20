"""The owner's Grafana scripts (grafana-smoke, plugin-setup), run as the owner runs them. A local HTTP server stands in
for the OTLP gateway and for Loki, and a stand-in `claude` records what it is asked, so nothing leaves the machine and
no real token is used."""

import base64
import json
import os
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from conftest import ROADMAP_SCRIPT, ROOT, run

SMOKE = ROOT / "scripts" / "grafana-smoke"
SETUP = ROOT / "scripts" / "plugin-setup"
TOKEN = "glc_PLACEHOLDER-TOKEN-0000"
LOKI_TOKEN = "glc_PLACEHOLDER-READ-0000"
INSTANCE = "123456"
SECRETS = (TOKEN, LOKI_TOKEN, base64.b64encode(f"{INSTANCE}:{TOKEN}".encode()).decode())


class Stack:
    """An OTLP gateway answering `status` and a Loki holding `found` records for any query."""

    def __init__(self, status=200, found=1):
        received = self.received = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                received.append({"method": "POST", "path": self.path, "headers": dict(self.headers), "body": json.loads(body)})
                self.answer(status, b'{"error": "unsupported media type"}' if status == 415 else b"{}")

            def do_GET(self):
                received.append({"method": "GET", "path": self.path, "headers": dict(self.headers)})
                values = [["1797779142284422111", "{}"]] * found
                self.answer(200, json.dumps({"data": {"result": [{"stream": {}, "values": values}] if found else []}}).encode())

            def answer(self, code, payload):
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *_args):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.base = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def posts(self):
        return [request for request in self.received if request["method"] == "POST"]

    def close(self):
        self.server.shutdown()


@pytest.fixture
def stack():
    server = Stack()
    yield server
    server.close()


def grafana_env(stack, **extra):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("GRAFANA_", "CLAUDE_PLUGIN_OPTION_"))}
    return env | {"GRAFANA_OTLP_ENDPOINT": f"{stack.base}/otlp", "GRAFANA_INSTANCE_ID": INSTANCE, "GRAFANA_OTLP_TOKEN": TOKEN, "GRAFANA_SMOKE_LOOK_EVERY": "0"} | extra


def assert_no_secret(*texts):
    for text in texts:
        for secret in SECRETS:
            assert secret not in text


def smoke(env, *arguments):
    return run(sys.executable, SMOKE, *arguments, env=env, stdin="")


def test_without_apply_nothing_is_sent_and_the_token_is_masked(stack):
    status, out, err = smoke(grafana_env(stack))
    assert status == 0, err
    assert stack.received == []
    assert f"would POST {stack.base}/otlp/v1/logs" in out and "Authorization: <hidden" in out and "Nothing sent" in out
    assert '{service_name="coach-scores"} | json | id="' in out
    assert_no_secret(out, err)


def test_without_apply_and_without_a_token_it_asks_for_nothing(stack):
    env = grafana_env(stack)
    del env["GRAFANA_OTLP_TOKEN"]
    status, out, err = smoke(env)
    assert status == 0 and "asked for under --apply" in out and stack.received == []


def test_apply_sends_one_summary_the_way_the_hook_does(stack):
    status, out, err = smoke(grafana_env(stack), "--apply")
    assert status == 0, err
    (request,) = stack.posts()
    assert request["path"] == "/otlp/v1/logs" and request["headers"]["Content-Type"] == "application/json"
    assert request["headers"]["Authorization"] == "Basic " + SECRETS[2]
    record = request["body"]["resourceLogs"][0]["scopeLogs"][0]["logRecords"][0]
    summary = json.loads(record["body"]["stringValue"])
    assert summary["coach"] == "roadmap" and f'id="{summary["id"]}"' in out
    assert "HTTP 200: accepted" in out and "Explore" in out
    assert_no_secret(out, err)


def test_the_plugin_form_of_the_settings_is_used_as_the_hook_gets_it(stack):
    env = grafana_env(stack, CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT=f"{stack.base}/otlp", CLAUDE_PLUGIN_OPTION_OTLP_HEADERS="Authorization=Basic%20PLACEHOLDER")
    for key in ("GRAFANA_OTLP_ENDPOINT", "GRAFANA_INSTANCE_ID", "GRAFANA_OTLP_TOKEN"):
        del env[key]
    status, out, err = smoke(env, "--apply")
    assert status == 0, err
    assert stack.posts()[0]["headers"]["Authorization"] == "Basic PLACEHOLDER" and "PLACEHOLDER" not in out + err


def test_a_415_says_json_is_refused_without_the_token():
    refusing = Stack(status=415)
    try:
        status, out, err = smoke(grafana_env(refusing), "--apply")
    finally:
        refusing.close()
    assert status == 1 and "HTTP 415" in out and "JSON" in out and "#128" in out
    assert_no_secret(out, err)


@pytest.mark.parametrize(("code", "meaning"), [(401, "instance id or the token"), (403, "logs:write"), (404, "ending in /otlp"), (503, "try again later")])
def test_other_refusals_say_what_to_fix(code, meaning):
    refusing = Stack(status=code)
    try:
        status, out, _err = smoke(grafana_env(refusing), "--apply")
    finally:
        refusing.close()
    assert status == 1 and f"HTTP {code}" in out and meaning in out


def test_an_unreachable_gateway_is_exit_1(stack):
    status, out, _err = smoke(grafana_env(stack, GRAFANA_OTLP_ENDPOINT="http://127.0.0.1:9/otlp"), "--apply")
    assert status == 1 and "no answer from 127.0.0.1" in out


def test_with_loki_set_it_looks_for_the_record(stack):
    env = grafana_env(stack, GRAFANA_LOKI_URL=stack.base, GRAFANA_LOKI_USER="654321", GRAFANA_LOKI_TOKEN=LOKI_TOKEN)
    status, out, err = smoke(env, "--apply")
    assert status == 0, err
    (look,) = [request for request in stack.received if request["method"] == "GET"]
    query = urllib.parse.parse_qs(urllib.parse.urlparse(look["path"]).query)
    summary_id = json.loads(stack.posts()[0]["body"]["resourceLogs"][0]["scopeLogs"][0]["logRecords"][0]["body"]["stringValue"])["id"]
    assert look["path"].startswith("/loki/api/v1/query_range") and query["query"] == [f'{{service_name="coach-scores"}} | json | id="{summary_id}"']
    assert look["headers"]["Authorization"] == "Basic " + base64.b64encode(f"654321:{LOKI_TOKEN}".encode()).decode()
    assert "found in Loki: 1 record" in out
    assert_no_secret(out, err)


def test_a_record_loki_never_shows_is_exit_1():
    empty = Stack(found=0)
    try:
        env = grafana_env(empty, GRAFANA_LOKI_URL=empty.base, GRAFANA_LOKI_USER="654321", GRAFANA_LOKI_TOKEN=LOKI_TOKEN, GRAFANA_SMOKE_LOOKS="2")
        status, _out, err = smoke(env, "--apply")
    finally:
        empty.close()
    assert status == 1 and "not found in Loki after 2 looks" in err


def test_without_apply_loki_is_not_read(stack):
    status, out, _err = smoke(grafana_env(stack, GRAFANA_LOKI_URL=stack.base, GRAFANA_LOKI_USER="654321"))
    assert status == 0 and stack.received == [] and "would look in" in out


def test_look_sends_nothing_and_finds_a_saved_summary(stack, tmp_path):
    path = scored_save(tmp_path)
    summary_id = json.loads(path.read_text(encoding="utf-8"))["progress"]["summaries"][-1]["id"]
    env = {
        key: value
        for key, value in grafana_env(stack, GRAFANA_LOKI_URL=stack.base, GRAFANA_LOKI_USER="654321", GRAFANA_LOKI_TOKEN=LOKI_TOKEN).items()
        if "OTLP" not in key
    }
    status, out, err = smoke(env, "--look", "--save", path)
    assert status == 0, err
    assert stack.posts() == [] and f'id="{summary_id}"' in out and "found in Loki" in out
    assert_no_secret(out, err)


def test_look_without_a_file_finds_any_summary(stack):
    status, out, _err = smoke(grafana_env(stack, GRAFANA_LOKI_URL=stack.base, GRAFANA_LOKI_USER="654321", GRAFANA_LOKI_TOKEN=LOKI_TOKEN), "--look")
    (look,) = stack.received
    assert status == 0 and urllib.parse.parse_qs(urllib.parse.urlparse(look["path"]).query)["query"] == ['{service_name="coach-scores"}']


def test_look_without_loki_settings_is_exit_2(stack):
    status, out, _err = smoke(grafana_env(stack), "--look")
    assert status == 2 and "GRAFANA_LOKI_URL" in out and stack.received == []


def scored_save(tmp_path):
    path = tmp_path / "mine.save.json"
    path.write_text(run(sys.executable, ROADMAP_SCRIPT, "template")[1], encoding="utf-8")
    assert run(sys.executable, ROADMAP_SCRIPT, "score", path, "--date", "2026-12-20")[0] == 0
    return path


def test_save_sends_that_files_latest_summary(stack, tmp_path):
    path = scored_save(tmp_path)
    expected = json.loads(path.read_text(encoding="utf-8"))["progress"]["summaries"][-1]
    status, _out, err = smoke(grafana_env(stack), "--apply", "--save", path)
    assert status == 0, err
    assert json.loads(stack.posts()[0]["body"]["resourceLogs"][0]["scopeLogs"][0]["logRecords"][0]["body"]["stringValue"]) == expected


def test_a_save_file_with_no_summary_is_exit_2(stack, tmp_path):
    path = tmp_path / "new.save.json"
    path.write_text(run(sys.executable, ROADMAP_SCRIPT, "template")[1], encoding="utf-8")
    status, _out, err = smoke(grafana_env(stack), "--save", path)
    assert status == 2 and "no score summary" in err


@pytest.mark.parametrize("missing", ["GRAFANA_OTLP_ENDPOINT", "GRAFANA_INSTANCE_ID"])
def test_a_missing_setting_is_exit_2_and_names_it(stack, missing):
    env = grafana_env(stack)
    del env[missing]
    status, _out, err = smoke(env)
    assert status == 2 and missing in err


@pytest.fixture
def fake_claude(tmp_path):
    """A `claude` on PATH that records each call, and lists whatever installed.json and marketplaces.json hold."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "calls.jsonl"
    script = bin_dir / "claude"
    script.write_text(
        f"""#!{sys.executable}
import json, sys
from pathlib import Path
args = sys.argv[1:]
stdin = sys.stdin.read() if "--values-stdin" in args else ""
with open({str(log)!r}, "a") as log:
    log.write(json.dumps({{"args": args, "stdin": stdin}}) + "\\n")
if args[-1] == "--json":
    name = "marketplaces.json" if args[1] == "marketplace" else "installed.json"
    path = Path({str(tmp_path)!r}) / name
    print(path.read_text() if path.exists() else "[]")
""",
        encoding="utf-8",
    )
    script.chmod(0o755)

    def calls():
        return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []

    return bin_dir, calls


def setup_env(bin_dir, **extra):
    env = {key: value for key, value in os.environ.items() if not key.startswith(("GRAFANA_", "CLAUDE_PLUGIN_OPTION_"))}
    return env | {"PATH": f"{bin_dir}{os.pathsep}{env['PATH']}", "GRAFANA_OTLP_ENDPOINT": "https://otlp.example.test/otlp", "GRAFANA_INSTANCE_ID": INSTANCE} | extra


def changes(calls):
    return [call for call in calls if call["args"][-1] != "--json"]


def plugin_names():
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    return marketplace["name"], f"{marketplace['plugins'][0]['name']}@{marketplace['name']}"


def test_setup_without_apply_changes_nothing(fake_claude):
    bin_dir, calls = fake_claude
    status, out, err = run(sys.executable, SETUP, "--source", "owner/repo", env=setup_env(bin_dir, GRAFANA_OTLP_TOKEN=TOKEN), stdin="")
    assert status == 0, err
    assert changes(calls()) == [] and "would add marketplace owner/repo" in out and "would install" in out and "otlp_headers: Authorization=<hidden" in out
    assert_no_secret(out, err)


def test_setup_apply_adds_installs_and_configures_through_stdin(fake_claude):
    bin_dir, calls = fake_claude
    marketplace, plugin = plugin_names()
    status, out, err = run(sys.executable, SETUP, "--apply", "--source", "owner/repo", env=setup_env(bin_dir, GRAFANA_OTLP_TOKEN=TOKEN), stdin="")
    assert status == 0, err
    add, install, configure = changes(calls())
    assert add["args"] == ["plugin", "marketplace", "add", "owner/repo"] and install["args"] == ["plugin", "install", plugin]
    assert configure["args"] == ["plugin", "configure", plugin, "--values-stdin"]
    values = json.loads(configure["stdin"])
    assert values["otlp_endpoint"] == "https://otlp.example.test/otlp"
    assert values["otlp_headers"] == "Authorization=" + urllib.parse.quote("Basic " + SECRETS[2], safe="")
    assert_no_secret(out, err, json.dumps([call["args"] for call in calls()]))


def test_setup_skips_what_is_already_done(fake_claude, tmp_path):
    bin_dir, calls = fake_claude
    marketplace, plugin = plugin_names()
    (tmp_path / "marketplaces.json").write_text(json.dumps([{"name": marketplace}]))
    (tmp_path / "installed.json").write_text(json.dumps([{"id": plugin}]))
    env = setup_env(bin_dir)
    del env["GRAFANA_OTLP_ENDPOINT"]
    status, out, err = run(sys.executable, SETUP, "--apply", "--source", "owner/repo", env=env, stdin="")
    assert status == 0, err
    assert changes(calls()) == [] and "already added" in out and "already installed" in out and "no score destination set" in out


def test_setup_reports_a_failed_claude_call(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "claude").write_text("#!/bin/sh\ncase \"$*\" in *--json) echo '[]'; exit 0;; esac\necho nope >&2\nexit 1\n")
    (bin_dir / "claude").chmod(0o755)
    status, _out, err = run(sys.executable, SETUP, "--apply", "--source", "owner/repo", env=setup_env(bin_dir, GRAFANA_OTLP_TOKEN=TOKEN), stdin="")
    assert status == 1 and "failed: nope" in err
