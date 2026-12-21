# Installing in an organisation and seeing a score in Grafana

**The install and the score are two routes.** The organisation gets the coaches on claude.ai by Sync from GitHub, with
a zip upload as the fallback (step 1). claude.ai sends no scores: they reach Grafana only from Claude Code, where the
plugin's hook runs and `scripts/plugin-setup` has set the destination (steps 2 to 5). A claude.ai member who wants a
score in Grafana pushes it themselves (R45, step 1).

The owner's steps for #129, #138 and #171. #128's check is done and its result is in step 3. Every step that runs on
this machine is a script that prints what it would do and changes nothing until it is run again with `--apply`. Steps
in a web page (Grafana Cloud, claude.ai settings) are by hand, since no script here signs in to them.

Where each route stands, from the platform docs:

| Route | Coaches work | Scores sent by the plugin | Why |
|---|---|---|---|
| Claude Code (terminal, desktop, IDE) | Yes | Yes | Hooks load, and `userConfig` holds the destination ([platform support](https://claude.com/docs/plugins/platform-support)). |
| claude.ai chat | Yes | No | Hooks are ignored in chat (same page). The person pushes the summary themselves (R45, step 1). |
| Cowork | Yes | No | Hooks load, but Cowork does not prompt for `userConfig` values, so there is no destination (same page). |

So the end-to-end score test runs through Claude Code (#138); the claude.ai sync is how the organisation's members get
the coaches.

## 1. The coaches in the claude.ai organisation

An Owner or Primary Owner of a Team or Enterprise organisation, with Skills enabled
([manage plugins](https://support.claude.com/en/articles/13837433-manage-plugins-for-your-organization)). Sync from
GitHub is the route in use: the owner's organisation has the coaches by it, checked on 2026-12-21 with the synced
plugin at the version on main. The upload is the fallback and has not been tried.

### Sync from GitHub (in use)

1. **Organization settings > Plugins & skills > Marketplaces > Add > Sync from GitHub**. The Claude GitHub App must be
   installed on the repository.
2. Fill in the dialog:
   - **Repository**: this repository. The dialog shows only private and internal repositories; to use a public one,
     it says to fork it to a private repository first.
   - **Marketplace name**: the name members see.
   - **Sync automatically**: on. GitHub then tells claude.ai about every push through a webhook, so every merge to
     main reaches members without another step.
   - **Default access**: what members get, such as available to install or installed by default.
3. The marketplace shows **Synced** with the commit it synced and the time. Check the commit is main's latest:

```bash
git log -1 --format='%h %cd' origin/main
```

### After the repository is public (#171)

This repository goes public as it is, by `scripts/publish --in-place`; no fresh repository takes its place. The admin
page says a synced marketplace must come from a private or internal repository, and nobody has checked what happens to
one whose repository becomes public. After going public, merge something to main and look at the marketplace's commit
and time, as in step 3 above.

> **Result of the check after going public (#171): not yet checked.** The owner replaces this line with what
> happened: whether the marketplace still shows a new merge, and, if it does not, which route replaced it.

If it stops syncing, the upload below needs no repository at all. A private repository the organisation syncs from
instead is #178, and no release reaches one yet.

### Upload (fallback)

1. Make the zip. `scripts/plugin-zip` builds it from the committed plugin folder, with the manifest at its root, and
   refuses unless the folder has no uncommitted change and the zip holds exactly the files `scripts/install-unit` says
   ship. The dry run lists them:

```bash
scripts/plugin-zip
```

```bash
scripts/plugin-zip --apply
```

2. **Organization settings > Plugins & skills > Marketplaces > Add > Upload a plugin**, and choose `plugin.zip` from
   the checkout's root (the limit is 200 MB). An uploaded plugin does not update itself: repeat this after each
   release.

### Check it as a member

1. Start a chat in claude.ai and ask for a roadmap: the roadmap coach should load. Ask it to check whether the roadmap
   is ready, so it runs its readiness script in claude.ai's code-execution sandbox.
2. Nothing is sent from chat. A member who wants a score in their Grafana downloads the save file and pushes its
   latest summary from a checkout of this repository, with the destination from step 2 set:

```bash
scripts/grafana-smoke --apply --save <downloaded>.save.json
```

## 2. The score destination

`scripts/grafana-smoke` and `scripts/plugin-setup` read the destination from the environment, in either of two forms
(`scripts/grafana_common.py`). Use the first where Claude Code already sends to the stack; no new token is made.

### A destination Claude Code already holds

Where Claude Code already sends its own telemetry to the stack, it holds an OTLP endpoint and headers in the form the
plugin takes: the base endpoint, without `/v1/logs`, and headers as `key=value` pairs separated by commas with
percent-encoded values (the `OTEL_EXPORTER_OTLP_HEADERS` form). Pass those two values as the plugin's own settings.
With both set, the scripts need no instance id, make no token and ask for nothing. If they are in the shell as
Claude Code's telemetry variables:

```bash
export CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT="$OTEL_EXPORTER_OTLP_ENDPOINT" CLAUDE_PLUGIN_OPTION_OTLP_HEADERS="$OTEL_EXPORTER_OTLP_HEADERS"
```

If they are kept somewhere else, such as Claude Code's settings file, set the two variables from there. The headers
value is a secret: the scripts print header names only, never a value. #128's check ran this way.

### A new Grafana Cloud token (by hand)

In the Grafana Cloud portal, open the stack:

1. **OpenTelemetry** tile, **Configure**: note the OTLP endpoint (it ends in `/otlp`) and the instance id, and
   generate a token. It needs the `logs:write` scope ([send data with OTLP](https://grafana.com/docs/grafana-cloud/send-data/otlp/send-data-otlp/)).

Put the values that are not secret in the shell. Leave the token out: each script asks for it with a hidden prompt
when it needs it, and never prints it.

```bash
export GRAFANA_OTLP_ENDPOINT=https://otlp-gateway-<zone>.grafana.net/otlp GRAFANA_INSTANCE_ID=<instance id>
```

### To have the scripts look in Loki (optional, either form)

**Loki** tile, **Details**: note the URL and the user (the Loki instance id), and create a token with `logs:read`
under Cloud Access Policies ([query logs](https://grafana.com/docs/grafana-cloud/send-data/logs/authenticate-to-query-logs/)).
This one only lets the scripts look for the record; skip it and run the query a script prints in Explore instead.

```bash
export GRAFANA_LOKI_URL=https://logs-prod-<n>.grafana.net GRAFANA_LOKI_USER=<loki user>
```

## 3. Does the gateway take JSON? Yes (#128, done)

Checked on 2026-12-21 and recorded on #128. The owner ran `scripts/grafana-smoke --apply` against a Grafana Cloud OTLP
gateway, with a destination Claude Code already held (step 2, first form). It printed
`HTTP 204: accepted. The gateway takes the OTLP/HTTP JSON encoding.`, and the record was found in Loki by the query
the script printed, `{service_name="coach-scores"} | json | id="<summary id>"`. So JSON works end to end, and no
protobuf sender or collector is needed.

Run it again to check a different destination. `scripts/grafana-smoke` makes a fresh score summary with the roadmap
coach's own script and sends it with the plugin's own sender, so the request is exactly what the hook sends. First the
dry run, which shows the URL, the body and the headers with every value masked:

```bash
scripts/grafana-smoke
```

Then the send. It asks for whichever token step 2 left out, and with the Loki settings it looks for the record for up
to a minute:

```bash
scripts/grafana-smoke --apply
```

| It prints | Meaning | Next |
|---|---|---|
| `HTTP 204: accepted` (or another 2xx), then `found in Loki` | JSON works end to end | Step 4 |
| `HTTP 415` | This gateway refuses the JSON encoding, unlike the one checked | Open an issue: the choice is protobuf or a collector |
| `HTTP 401` or `403` | Wrong headers, instance id or token, or the token lacks `logs:write` | Fix the value and run again |
| `HTTP 404` | Wrong endpoint | Use the base URL ending in `/otlp` |
| `not found in Loki` | Accepted, but the query did not find it | Run the printed query in Explore over the last hour before recording a failure |

The record carries a random learner id, printed with it. It is a test record, so leave it out when counting first
users' progress.

## 4. Install the plugin in Claude Code with the destination set (#138)

`scripts/plugin-setup` adds this repository as a marketplace, installs the plugin from it, and saves the destination
from step 2 through `claude plugin configure --values-stdin`, so the headers go to Claude Code's credential store and
not into an argument, a file or the screen. Each step is skipped when already done. By default the source is this
checkout's GitHub origin, which works while the repository is private as long as `git` can read it; `--source .`, run
from the checkout's root, installs from this checkout instead.

```bash
scripts/plugin-setup
```

```bash
scripts/plugin-setup --apply
```

## 5. Run a coach session and see its score arrive (#138)

This is the first run of the hook with stored settings; #128 ran the sender by hand.

1. Start a new Claude Code session in any folder, so the plugin loads, and ask for a roadmap.
2. Carry on until the coach scores the roadmap. The first time, it shows the summary and the destination's host and
   asks whether to send it (R44): say yes. The plugin's hook sends it when the coach next writes the save file.
3. Look for that session's summary, naming the save file the coach wrote:

```bash
scripts/grafana-smoke --look --save <folder>/<name>.save.json
```

Without `--save` it looks for any score summary in the last day. Without the Loki settings it prints the query to run
in Explore. If the coach says the summary was not sent, it shows the reason (the same status meanings as in step 3).

## 6. Resume from a claude.ai Project's knowledge (#129, by hand)

R46 says a coach in a claude.ai Project finds a save file kept in the Project's knowledge, so "resume" needs no
attachment. Nobody has checked that the file reaches the code-execution sandbox, where the coach's script opens it.
No script can run this test: it happens in claude.ai's web pages, which nothing here signs in to. Do it as a member,
in the organisation that has the coaches by step 1.

1. Create a Project in claude.ai, start a chat in it, and ask for a roadmap. Answer a few questions until the coach
   has scored once and offered the save file. Download it.
2. Open the Project's knowledge panel and add the downloaded save file (`<name>.save.json`).
3. Start a **new** chat in the same Project. Attach nothing. Say "resume".
4. Watch what the coach does:
   - **Pass:** it names where you stopped (the principles at their stages, your last readiness), and when it checks the
     roadmap its script reads the file without an error.
   - **Fail:** it asks you to attach the file, says it cannot find one, or its script reports the file missing or
     unreadable.
5. If it passed, ask it to check whether the roadmap is ready, so the script runs on the file from knowledge again.

## 7. The code-execution domain allowlist (by hand, not needed for the release)

#138 notes that a Team or Enterprise owner can let claude.ai's code-execution sandbox reach Grafana:
**Organization settings > Capabilities > Code execution and file creation**, choose **Package managers and specific
domains**, and add the OTLP gateway's host, such as `otlp-gateway-<zone>.grafana.net`. Add the exact host: whether the
list takes wildcards is not documented.

That alone sends nothing: a skill in claude.ai cannot hold the token, so sending from claude.ai needs its own design
(#138). Leave the allowlist unchanged until that design exists; R45's push in step 1 is the launch route.

## 8. What to record

On **#138**: the route (Claude Code), how the plugin was installed (`scripts/plugin-setup --apply`, and from which
source), the destination type (a Grafana Cloud OTLP gateway), what arrived and when, and anything that failed, with
the `scripts/grafana-smoke --look` output and the Claude Code version (`claude --version`).

On **#129**: pass or fail, and for a fail the coach's exact words or the script's error; whether the Project's
knowledge had other files in it; and whether the coach said where it found the file. Then R46 is marked verified, or
changed to "attach the save file each time" by a pull request.

On **#171**: after the repository is public, whether the marketplace still syncs a new merge (commit and time). If it
does not, whether the upload or a private repository (#178) replaces it. Either way, the result goes in the marked
line in step 1.
