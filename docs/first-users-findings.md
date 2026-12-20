# First users: what the platforms allow

What was found out, with sources and tests, before building #120 (keep a person's progress between sessions) and
#124 (send first users' mastery scores to their own Grafana). The rules built on it are R39 to R46 in
`requirements/plugin.md`, confirmed by the owner on 2026-12-20. Two things are not verified yet, each with its own
issue: that Grafana Cloud's gateway accepts OTLP as JSON, and that a claude.ai Project resumes from a save file in its
knowledge.

Sources were read on 2026-12-20. "Tested" means a run on this machine with Claude Code 2.1.331; "docs" means the page
linked. Quotes are short; where only a summary of a page was available, it says so.

## Findings

### 1. Claude Code plugin settings

| Question | Answer | Evidence |
|---|---|---|
| Can `plugin.json` declare user settings? | Yes: a top-level `userConfig` object. Each option has `type` (`string`, `number`, `boolean`, `directory`, `file`), `title`, `description`, and optional `required`, `default`, `sensitive`. | [plugins reference](https://code.claude.com/docs/en/plugins-reference). Tested: `claude plugin validate` accepts a manifest with two string options, one `sensitive: true`. |
| A sensitive one, for an auth header? | Yes. `sensitive: true` masks input and stores the value in the credential store, not `settings.json`. | Docs as above. Tested: the secret landed in `~/.claude/.credentials.json` under `pluginSecrets.<plugin>@<marketplace>.<key>` (Linux has no keychain; macOS uses the Keychain, per [settings reference](https://code.claude.com/docs/en/settings-reference), `pluginConfigs`). |
| How are they set? | Claude Code prompts when the plugin is enabled; non-sensitive options also show in `/config`. From a shell: `claude plugin install <id> --config key=value` or `claude plugin configure <id> --values-stdin`. | Docs (plugins reference). Tested: both CLI routes exist in 2.1.331 (`claude plugin install --help`, `claude plugin configure --help`); `--config` stored both values. |
| Where are non-sensitive values kept? | `pluginConfigs` in the **user** `settings.json`, keyed by plugin id, even for a plugin installed at local scope. | Tested: a `--scope local` install wrote the endpoint to `~/.claude/settings.json` `pluginConfigs`, not to the project's `settings.local.json`. Settings reference gives the key's scope as user or managed. |
| How do scripts read them? | Only some components see them. **Hooks** get every option, sensitive included, as `CLAUDE_PLUGIN_OPTION_<KEY>` (key upper-cased). MCP and LSP server config and exec-form hook args can use `${user_config.KEY}`. Skill text gets `${user_config.KEY}` for **non-sensitive** options only; a sensitive one becomes a placeholder. **Commands Claude runs with the Bash tool get none of them.** | Docs (plugins reference): "The variables aren't present in the environment of commands Claude runs through the Bash tool". Tested: a skill's Bash saw no `CLAUDE_PLUGIN_*` variable; its text showed the endpoint but a held-back placeholder for the secret; a `SessionStart` hook saw both `CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT` and `CLAUDE_PLUGIN_OPTION_OTLP_AUTH`. |
| Can skills share one script at the plugin layer? | Yes in Claude Code: `${CLAUDE_PLUGIN_ROOT}` is substituted in a plugin skill's text and `allowed-tools`, and points at the installed plugin, so `${CLAUDE_PLUGIN_ROOT}/scripts/send_score.py` works from any skill. A `bin/` folder would put it on the Bash PATH, but "claude.ai and Cowork don't install a plugin that has this directory". | Docs: [skills](https://code.claude.com/docs/en/skills), plugins reference. Tested: the skill text resolved `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` to the installed paths. |
| Does `scripts/install-unit` deliver it? | **No, not today.** U04 lets ship only `plugin.json` and files under `skills/<name>/`; a `plugin/scripts/` or `plugin/hooks/` file fails the check. Every install route copies the `plugin/` folder, so changing U04 is what lets it ship. That is a check edit, so the owner approves it. | `scripts/install-unit`, `ALLOWED`. |
| Reuse the standard `OTEL_EXPORTER_OTLP_*` variables? | Not as the plugin's setting. They configure Claude Code's **own** telemetry exporter (with `CLAUDE_CODE_ENABLE_TELEMETRY=1`), are ignored in project settings, and setting them would also redirect Claude Code's own data. | [monitoring](https://code.claude.com/docs/en/monitoring-usage), [env vars](https://code.claude.com/docs/en/env-vars). |

Consequence: in Claude Code the sending code must run where the secret is: a **hook** (or an MCP server). A script the
coach runs through Bash never sees the token, and that is what keeps the token out of the conversation and out of
every file the coach writes.

### 2. claude.ai chat: network and settings

All from Anthropic's help pages and docs; none was tested in a real claude.ai chat. The help pages show only relative
"updated" dates.

| Question | Answer | Evidence |
|---|---|---|
| Can a skill's script reach an outside HTTPS address? | Only if the account's network egress allows that host. Free, Pro and Max: one "Allow network egress" toggle under Settings > Capabilities, described as installing packages from approved sources. Team: on by default, **package managers only**. Enterprise: off by default. | [Create and edit files](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude); [skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview): skills "might have full, partial, or no network access". |
| Is egress allowlisted? Can a domain be added? | Yes. The default list is package registries, GitHub and Anthropic's API; no Grafana host. Team and Enterprise **owners** can choose "package managers and specific domains" and add a domain, or "all domains". No page says an individual Pro or Max user can add one. | Same help page, Organization settings > Capabilities. |
| Can a skill read a per-user setting? | No documented way: no secrets store or environment for skills in claude.ai. Anthropic's guidance is to keep credentials out of skills and use a connector so each person signs in. | [Skills how-to](https://claude.com/docs/skills/how-to). `userConfig` in claude.ai is not documented either. |
| How do skills get there; does plugin-level code reach them? | A person uploads a skill ZIP (its folder at the root) or a **plugin** ZIP ("Add > Upload plugin"); Team and Enterprise owners can provision either. In a chat, a plugin's skills load, but **hooks and local MCP servers are ignored**, and a plugin with `bin/` is not installed. "In chat on claude.ai, the skill's whole folder, scripts included, is copied into the code execution sandbox"; nothing says files outside the skill's folder are copied. | [Plugin platform support](https://claude.com/docs/plugins/platform-support), [skills how-to](https://claude.com/docs/skills/how-to), [manage plugins](https://support.claude.com/en/articles/13837433-manage-plugins-for-your-organization). |

Consequence: in a claude.ai chat the coach has no token, no hook to send with, and most likely no route to the
destination. Sending there is the fallback below, not a feature: the coach shows the summary for the person to push.
Plugin-level sending code needs to reach only Claude Code, where the hook runs from `${CLAUDE_PLUGIN_ROOT}`.

### 3. claude.ai Projects

| Question | Answer | Evidence |
|---|---|---|
| Can the coach tell a Project knowledge file from an attachment? | **Not documented.** Project files are "accessible through Claude's computing environment while remaining in context", with no path given; large knowledge switches to retrieval. Third-party bug reports disagree on whether a `/mnt/project` folder exists. The coach should not depend on telling them apart: it reads the save file wherever it is. | [Create and edit files](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude), [What are Projects](https://support.claude.com/en/articles/9517075-what-are-projects). |
| Can a skill's output be written to Project knowledge? | **No documented way.** Members with edit rights change knowledge themselves; files Claude makes are downloaded from the chat (30 MB limit) or saved to Google Drive. So the person replaces the save file in the Project by hand. | Same pages. |
| Do Project instructions apply to a skill? | Project instructions apply to every chat in that Project ("only apply to chats within that project"); how they combine with an active skill is not documented. | [Personalization features](https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features). |
| Memory instead? | Memory persists across chats and Projects keep their own, but it is summarised topics, not a file the readiness script can read, so it cannot hold the save file. | [Chat search and memory](https://support.claude.com/en/articles/11817273-using-claude-s-chat-search-and-memory-to-build-on-previous-context). |

Not tested: a real chat in a Project with a save file in knowledge. The first build step for #120 is that test, run by
the owner: does "resume" find the file without an attachment, and can the coach's script open it?

### 4. Grafana: the minimal OTLP/HTTP JSON request

| Question | Answer | Evidence |
|---|---|---|
| Transport | `POST <base>/v1/logs` (or `/v1/metrics`), `Content-Type: application/json`, success is `200 OK`; a partial success is also `200` and must not be retried; other `4xx`/`5xx` must not be retried. | [OTLP spec](https://opentelemetry.io/docs/specs/otlp/). |
| JSON rules | Keys in lowerCamelCase; enums as integers; 64-bit integers (such as `timeUnixNano`, `intValue`) as decimal strings. | OTLP spec, [proto specification](https://github.com/open-telemetry/opentelemetry-proto/blob/main/docs/specification.md). |
| Base URL | The exporter convention: a base URL with the signal path appended (`/v1/logs`). | [exporter spec](https://opentelemetry.io/docs/specs/otel/protocol/exporter/). |
| Grafana Cloud | Base `https://otlp-gateway-<zone>.grafana.net/otlp`, so logs go to `.../otlp/v1/logs`. Auth is HTTP Basic: `Authorization: Basic base64(<instance-id>:<access-policy-token>)`, token with `logs:write` (and `metrics:write` for metrics). | [Grafana Cloud OTLP](https://grafana.com/docs/grafana-cloud/send-data/otlp/send-data-otlp/) for the endpoint; the Basic-auth recipe is from a [Grafana community answer](https://community.grafana.com/t/how-to-create-otlp-auth-header-otel-exporter-otlp-headers-for-grafana-cloud/128160/13), not the docs page. Grafana's [format considerations](https://grafana.com/docs/grafana-cloud/send-data/otlp/otlp-format-considerations/) name protobuf as supported and JSON as for low-traffic testing only. **Not verified:** that the gateway accepts JSON; `scripts/grafana-smoke` tests it (#128). |
| Self-hosted | An OpenTelemetry Collector `otlp` receiver with `http` on port 4318 accepts JSON, choosing the encoding from `Content-Type`. Grafana Alloy's `otelcol.receiver.otlp` listens on `0.0.0.0:4318` by default. Loki's native `/otlp` endpoint and Mimir's `/otlp/v1/metrics` document protobuf; JSON there is not confirmed, so point the coach at a collector or Alloy, not at Loki or Mimir directly. | [otlpreceiver README](https://github.com/open-telemetry/opentelemetry-collector/blob/main/receiver/otlpreceiver/README.md), [Alloy](https://grafana.com/docs/alloy/latest/reference/components/otelcol/otelcol.receiver.otlp/), [Loki OTLP](https://grafana.com/docs/loki/latest/send-data/otel/), [Mimir HTTP API](https://grafana.com/docs/mimir/latest/references/http-api/). |
| Which signal | A **log record**: one per session, its body the summary as JSON, so Loki's `| json` parser reads every field, and the person's id stays out of metric labels, where each distinct value costs memory. | [LogQL](https://grafana.com/docs/loki/latest/query/log_queries/), [metrics concepts](https://opentelemetry.io/docs/concepts/signals/metrics/). |

Tested: a 20-line sender using only `urllib.request`, `json` and `time` posted this to a local capture server, which
saw `POST /v1/logs`, `Content-Type: application/json` and an `Authorization` header (placeholder credentials):

```json
{"resourceLogs": [{"resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "coach"}}]},
  "scopeLogs": [{"scope": {"name": "score-summary", "version": "1"},
    "logRecords": [{"timeUnixNano": "1797779142284422111", "severityText": "INFO",
      "body": {"stringValue": "{\"coach\": \"roadmap\", \"readiness\": 52, \"baseline_readiness\": 40}"},
      "attributes": [{"key": "coach", "value": {"stringValue": "roadmap"}},
                     {"key": "readiness", "value": {"intValue": "52"}}]}]}]}]}
```

Not tested: a real Grafana Cloud stack or collector (none was available here, and none was downloaded). The first
build step is one send to the owner's own stack.
