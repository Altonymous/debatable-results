# Installing in an organisation and seeing a score in Grafana

**The install and the score are two routes.** The organisation gets the coaches on claude.ai by uploading the plugin's
zip into a marketplace of its own, since this repository is public and Sync from GitHub takes only a private or
internal one (step 1). claude.ai sends no scores, and neither does a copy the organisation hands out (#238): they
reach Grafana only from Claude Code, where the plugin's hook runs and `scripts/plugin-setup` has set the destination
(steps 2 to 5). A claude.ai member who wants a score in Grafana pushes it themselves (R45, step 1).

Every check these steps were written for has been run, on 2026-12-21, and each step says what was found. Every step
that runs on this machine is a script that prints what it would do and changes nothing until it is run again with
`--apply`. Steps in a web page (Grafana Cloud, claude.ai settings) are by hand, since no script here signs in to them.

Where each route stands, from the platform docs:

| Route | Coaches work | Scores sent by the plugin | Why |
|---|---|---|---|
| Claude Code (terminal, desktop, IDE) | Yes | Yes | Hooks load, and `userConfig` holds the destination ([platform support](https://claude.com/docs/plugins/platform-support)). |
| claude.ai chat | Yes | No | Hooks are ignored in chat (same page). The person pushes the summary themselves (R45, step 1). |
| Cowork | Yes | No | Hooks load, but Cowork does not prompt for `userConfig` values, so there is no destination (same page). |

So the end-to-end score test runs through Claude Code; the upload is how the organisation's members get the coaches.

## 1. The coaches in the claude.ai organisation

An Owner or Primary Owner of a Team or Enterprise organisation, with Skills enabled
([manage plugins](https://support.claude.com/en/articles/13837433-manage-plugins-for-your-organization)).

| The repository the organisation installs from | Route |
|---|---|
| Public, as this one is | Upload the zip into a new empty marketplace |
| Private or internal, such as a private mirror of this one (#178) | Sync from GitHub |

> **Result of the check after going public (#171), 2026-12-21.** While this repository was private, Sync from GitHub
> worked and the synced plugin showed the version on main. After `scripts/publish --in-place --apply` made it public,
> the organisation's synced marketplace failed to sync; the error text was not captured. The owner switched to the
> upload below, which showed the plugin at version 0.32.1 with 2 skills. Not verified: whether members kept the last
> synced copy while the sync was failing, and a coach session from the uploaded copy.

### Upload into a new empty marketplace (for a public repository)

1. Make the zip. `scripts/plugin-zip` builds it from the committed plugin folder, with the manifest at its root, and
   refuses unless the folder has no uncommitted change and the zip holds exactly the files `scripts/install-unit` says
   ship. The dry run lists them:

```bash
scripts/plugin-zip
```

```bash
scripts/plugin-zip --apply
```

2. **Organization settings > Plugins & skills > Marketplaces > Add marketplace > New empty marketplace**, described
   there as "A named marketplace your organization uploads plugins to", and give it the name members see. The dialog
   has no "Upload a plugin" entry, whatever the linked page says; its other entries are Browse Anthropic sources, Sync
   from GitHub and Sync from GitLab.
3. Open the new marketplace and, on its Plugins list, choose **Add plugins** and pick `plugin.zip` from the checkout's
   root. The names of the controls after that one were not written down.
4. The Plugins list then shows the plugin with its version, its number of skills and its audience, such as
   "Everyone · available". Check the version is main's:

```bash
git describe --tags --abbrev=0 origin/main
```

5. Remove any marketplace still synced from this repository, so members do not get two copies.

An uploaded plugin does not update itself: repeat steps 1, 3 and 4 after each release. Taking that step by hand
away, by a private mirror to sync from or an automated upload, is #178.

### Sync from GitHub (for a private or internal repository)

This is how the organisation had the coaches until the repository went public. It applies again only to a private
repository the organisation syncs from, and no release reaches one yet. A private mirror is one of the two routes
#178 names; an automated upload is the other.

1. **Organization settings > Plugins & skills > Marketplaces > Add marketplace > Sync from GitHub**. The Claude GitHub
   App must be installed on the repository.
2. Fill in the dialog:
   - **Repository**: the private repository. The dialog shows only private and internal repositories; to use a public
     one, it says to fork it to a private repository first.
   - **Marketplace name**: the name members see.
   - **Sync automatically**: on. GitHub then tells claude.ai about every push through a webhook, so every merge to
     main reaches members without another step.
   - **Default access**: what members get, such as available to install or installed by default.
3. The marketplace shows **Synced** with the commit it synced and the time. Check the commit is main's latest:

```bash
git log -1 --format='%h %cd' origin/main
```

### Check it as a member

1. Start a chat in claude.ai and ask for a roadmap: the roadmap coach should load. Ask it to check whether the roadmap
   is ready, so it runs its readiness script in claude.ai's code-execution sandbox. This worked from the synced copy;
   it has not been verified from the uploaded copy.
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

## 4. Install the plugin in Claude Code with the destination set (#138, done)

`scripts/plugin-setup` adds this repository as a marketplace, installs the plugin from it, and saves the destination
from step 2 through `claude plugin configure --values-stdin`, so the headers go to Claude Code's credential store and
not into an argument, a file or the screen. Each step is skipped when already done. By default the source is this
checkout's GitHub origin. To install from a checkout instead, pass its full path as `--source`: Claude Code refuses a
bare `.`, and the dry run does not catch that (#237).

```bash
scripts/plugin-setup
```

```bash
scripts/plugin-setup --apply
```

## 5. Run a coach session and see its score arrive (#138, done)

Run on 2026-12-21 and recorded on #138: Claude Code in a terminal, plugin v0.32.1 installed by step 4 from a checkout.
The coach showed the summary, named the destination's host and asked; on "yes" the hook sent it, and the record was
found with `{service_name="coach-scores"}`. A session that loads the organisation's copy instead has no destination
and sends nothing (#238), so start the session where step 4's install is the one that loads.

1. Start a new Claude Code session in any folder, so the plugin loads, and ask for a roadmap.
2. Carry on until the coach scores the roadmap. The first time, it shows the summary and the destination's host and
   asks whether to send it (R44): say yes. The plugin's hook sends it when the coach next writes the save file.
3. Look for that session's summary, naming the save file the coach wrote:

```bash
scripts/grafana-smoke --look --save <folder>/<name>.save.json
```

Without `--save` it looks for any score summary in the last day. Without the Loki settings it prints the query to run
in Explore. If the coach says the summary was not sent, it shows the reason (the same status meanings as in step 3).

## 6. Resume from a claude.ai Project's knowledge (#129, done, by hand)

R46 says a coach in a claude.ai Project finds a save file kept in the Project's knowledge, so "resume" needs no
attachment. It passed on 2026-12-21, with the copy the organisation then had by sync: once the save file was in the
Project's knowledge, a new chat resumed from it with nothing attached, and the coach's script opened it (#129).
No script can run this test: it happens in claude.ai's web pages, which nothing here signs in to. To run it again, do
it as a member, in the organisation that has the coaches by step 1.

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

## 8. Where the results are

Each check's run is on its issue: the gateway and JSON on #128, the Claude Code install and the score on #138, the
Project resume on #129, and the synced marketplace after going public on #171, with its result in step 1. Still open:
releases reaching the organisation with no step by hand, by a private mirror or an automated upload (#178), a score
destination for the organisation's copy (#238), and `scripts/plugin-setup` taking a bare `.` in its dry run (#237).
