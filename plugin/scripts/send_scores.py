#!/usr/bin/env python3
"""Sends a coach's new score summaries to the person's own OpenTelemetry destination (R43).

Run by the plugin's PostToolUse hook each time the coach writes a save file, for every coach. It reads the hook's
JSON from stdin and the destination from the plugin's settings, which Claude Code passes to hooks only, as
CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT and CLAUDE_PLUGIN_OPTION_OTLP_HEADERS. The coach never sees the headers, so the
token cannot reach the chat or any file the coach writes.

Nothing is sent unless the endpoint is set and the save file says the person agreed (progress.sending is "yes",
R44). Each summary is sent once: the ids already sent are kept in CLAUDE_PLUGIN_DATA, never in the save file.

Exit status: 0 nothing to do or every summary sent, 2 a send failed (Claude Code shows stderr to the coach, which
then shows the person the summary to push themselves, R45).

Standard library only.
"""

import json
import os
import re
import shlex
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SAVE_SUFFIX = ".save.json"
TIMEOUT_SECONDS = 10


def otlp_body(summary, time_unix_nano):
    """One OTLP log record whose body is the summary as JSON (OTLP/HTTP JSON encoding: int64 values as strings)."""

    def value(item):
        if isinstance(item, bool):
            return {"boolValue": item}
        if isinstance(item, int):
            return {"intValue": str(item)}
        return {"stringValue": str(item)}

    flat = {key: item for key, item in summary.items() if key != "stages" and item is not None} | {f"stages.{key}": item for key, item in summary["stages"].items()}
    return {
        "resourceLogs": [
            {
                "resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "coach-scores"}}]},
                "scopeLogs": [
                    {
                        "scope": {"name": "score-summary", "version": str(summary["schema"])},
                        "logRecords": [
                            {
                                "timeUnixNano": str(time_unix_nano),
                                "severityNumber": 9,
                                "severityText": "INFO",
                                "body": {"stringValue": json.dumps(summary, sort_keys=True)},
                                "attributes": [{"key": key, "value": value(flat[key])} for key in sorted(flat)],
                            }
                        ],
                    }
                ],
            }
        ]
    }


def save_files(event):
    """The save files this tool call wrote: a Write or Edit of one, or a coach script's command naming one."""
    tool_input = event.get("tool_input") or {}
    cwd = Path(event.get("cwd") or ".")
    if event.get("tool_name") == "Bash":
        try:
            words = shlex.split(str(tool_input.get("command", "")))
        except ValueError:
            return []
        if not any(word.endswith("_check.py") for word in words):
            return []
        candidates = [word for word in words if word.endswith(SAVE_SUFFIX)]
    else:
        candidates = [str(tool_input.get("file_path", ""))]
    return [cwd / path for path in candidates if path.endswith(SAVE_SUFFIX)]


def headers_from(setting):
    """OTEL_EXPORTER_OTLP_HEADERS form: key=value pairs separated by commas, values percent-encoded."""
    headers = {}
    for pair in filter(None, (part.strip() for part in setting.split(","))):
        key, sep, value = pair.partition("=")
        if not sep or not key.strip():
            raise ValueError("the destination headers setting must be key=value pairs separated by commas")
        headers[key.strip()] = urllib.parse.unquote(value.strip())
    return headers


def logs_url(endpoint):
    parsed = urllib.parse.urlparse(endpoint)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("the score destination must be an http or https URL")
    return endpoint.rstrip("/") + "/v1/logs"


def unsent(path):
    try:
        progress = json.loads(path.read_text(encoding="utf-8")).get("progress")
    except (OSError, ValueError, AttributeError):
        return []
    if not isinstance(progress, dict) or progress.get("sending") != "yes":
        return []
    return [entry for entry in progress.get("summaries") or [] if isinstance(entry, dict) and re.fullmatch(r"[0-9a-f]{16}", str(entry.get("id")))]


def post(url, headers, body):
    request = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST", headers={**headers, "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return response.status


def main():
    endpoint = os.environ.get("CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT", "").strip()
    if not endpoint:
        return 0
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    summaries = [summary for path in save_files(event if isinstance(event, dict) else {}) for summary in unsent(path)]
    if not summaries:
        return 0
    data = Path(os.environ.get("CLAUDE_PLUGIN_DATA") or Path.home() / ".claude" / "plugins" / "data" / "score-sender")
    log = data / "sent-summaries.json"
    try:
        sent = set(json.loads(log.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        sent = set()
    summaries = [summary for summary in summaries if summary["id"] not in sent]
    if not summaries:
        return 0
    try:
        url, headers = logs_url(endpoint), headers_from(os.environ.get("CLAUDE_PLUGIN_OPTION_OTLP_HEADERS", ""))
        for summary in summaries:
            post(url, headers, otlp_body(summary, time.time_ns()))
            sent.add(summary["id"])
    except urllib.error.HTTPError as error:
        reason = f"the destination answered {error.code}"
    except (urllib.error.URLError, OSError, ValueError) as error:
        reason = str(getattr(error, "reason", error))
    else:
        reason = None
    data.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps(sorted(sent)), encoding="utf-8")
    if reason:
        host = urllib.parse.urlparse(endpoint).hostname or "the destination"
        print(f"Score summary not sent to {host}: {reason}. Show the person the summary to push themselves (R45).", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
