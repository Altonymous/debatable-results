# Installing in an organisation and seeing a score in Grafana

**An organisation install on claude.ai sends no scores.** It gives members the coaches; scores reach Grafana only from
Claude Code, where the plugin's hook runs. A claude.ai member who wants a score in Grafana pushes it themselves (R45,
step 5).

The owner's steps for #11, #129 and #138, with #128's check first. Every step that runs on this machine is a script that prints what
it would do and changes nothing until it is run again with `--apply`. Steps in a web page (Grafana Cloud, claude.ai
settings) are by hand, since no script here signs in to them.

Where each route stands, from the platform docs:

| Route | Coaches work | Scores sent by the plugin | Why |
|---|---|---|---|
| Claude Code (terminal, desktop, IDE) | Yes | Yes | Hooks load, and `userConfig` holds the destination ([platform support](https://claude.com/docs/plugins/platform-support)). |
| claude.ai chat | Yes | No | Hooks are ignored in chat (same page). The person pushes the summary themselves (R45, step 5). |
| Cowork | Yes | No | Hooks load, but Cowork does not prompt for `userConfig` values, so there is no destination (same page). |

So the end-to-end test runs through Claude Code; the claude.ai install shows that the organisation's members get the
coaches.

## 1. Collect the Grafana Cloud values (by hand)

In the Grafana Cloud portal, open the stack:

1. **OpenTelemetry** tile, **Configure**: note the OTLP endpoint (it ends in `/otlp`) and the instance id, and
   generate a token. It needs the `logs:write` scope ([send data with OTLP](https://grafana.com/docs/grafana-cloud/send-data/otlp/send-data-otlp/)).
2. **Loki** tile, **Details**: note the URL and the user (the Loki instance id), and create a token with `logs:read`
   under Cloud Access Policies ([query logs](https://grafana.com/docs/grafana-cloud/send-data/logs/authenticate-to-query-logs/)).
   This one only lets the scripts look for the record; skip it to look in Explore instead.

Put the values that are not secret in the shell. Leave the tokens out: each script asks for a token with a hidden
prompt when it needs it, and never prints one.

```bash
export GRAFANA_OTLP_ENDPOINT=https://otlp-gateway-<zone>.grafana.net/otlp GRAFANA_INSTANCE_ID=<instance id>
```

```bash
export GRAFANA_LOKI_URL=https://logs-prod-<n>.grafana.net GRAFANA_LOKI_USER=<loki user>
```

## 2. Does the gateway take JSON? (#128)

`scripts/grafana-smoke` makes a fresh score summary with the roadmap coach's own script and sends it with the
plugin's own sender, so the request is exactly what the hook sends. First the dry run, which shows the URL, the body
and the headers with every value masked:

```bash
scripts/grafana-smoke
```

Then the send. It asks for the `logs:write` token, then, with the Loki settings, for the `logs:read` token, and looks
for the record for up to a minute:

```bash
scripts/grafana-smoke --apply
```

| It prints | Meaning | Next |
|---|---|---|
| `HTTP 200: accepted`, then `found in Loki` | JSON works end to end | Record the status and the printed query on #128, then step 3 |
| `HTTP 415` | The gateway refuses the JSON encoding | Record it on #128; the fallback plan is in this pull request |
| `HTTP 401` or `403` | Wrong instance id or token, or the token lacks `logs:write` | Fix the value and run again |
| `HTTP 404` | Wrong endpoint | Use the base URL ending in `/otlp` |
| `not found in Loki` | Accepted, but the query did not find it | Run the printed query in Explore over the last hour before recording a failure |

Grafana's own page says the gateway supports protobuf and that JSON should be used "ideally only for low-traffic
testing" ([format considerations](https://grafana.com/docs/grafana-cloud/send-data/otlp/otlp-format-considerations/)),
which suggests JSON is accepted; this run is what confirms it. One summary a session is low traffic.

The record carries a random learner id, printed with it. It is a test record, so leave it out when counting first
users' progress.

## 3. Install the plugin in Claude Code with the destination set

`scripts/plugin-setup` adds this repository as a marketplace, installs the plugin from it, and saves the destination
through `claude plugin configure --values-stdin`, so the headers go to Claude Code's credential store and not into an
argument, a file or the screen. Each step is skipped when already done. By default the source is this checkout's
GitHub origin, which works while the repository is private as long as `git` can read it; `--source .`, run from the
checkout's root, installs from this checkout instead.

```bash
scripts/plugin-setup
```

```bash
scripts/plugin-setup --apply
```

## 4. Run a coach session and see its score arrive (#138)

1. Start a new Claude Code session in any folder, so the plugin loads, and ask for a roadmap.
2. Carry on until the coach scores the roadmap. The first time, it shows the summary and the destination's host and
   asks whether to send it (R44): say yes. The plugin's hook sends it when the coach next writes the save file.
3. Look for that session's summary, naming the save file the coach wrote:

```bash
scripts/grafana-smoke --look --save <folder>/<name>.save.json
```

Without `--save` it looks for any score summary in the last day. Without the Loki settings it prints the query to run
in Explore. If the coach says the summary was not sent, it shows the reason (the same status meanings as in step 2).

Record on #138: the route (Claude Code), the destination (Grafana Cloud OTLP gateway), what arrived, and anything
that failed.

## 5. Make the coaches available to the claude.ai organisation (#11)

An Owner or Primary Owner of a Team or Enterprise organisation, with Skills enabled
([manage plugins](https://support.claude.com/en/articles/13837433-manage-plugins-for-your-organization)). The route is
Sync from GitHub; upload is the fallback.

### Sync from GitHub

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

What happens to the synced marketplace once this repository is public is not tested (#171). If it stops syncing, the
dialog's own answer is a private fork; the upload below needs no repository at all.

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
   latest summary from a checkout of this repository:

```bash
scripts/grafana-smoke --apply --save <downloaded>.save.json
```

## 6. Resume from a claude.ai Project's knowledge (#129, by hand)

R46 says a coach in a claude.ai Project finds a save file kept in the Project's knowledge, so "resume" needs no
attachment. Nobody has checked that the file reaches the code-execution sandbox, where the coach's script opens it.
No script can run this test: it happens in claude.ai's web pages, which nothing here signs in to. Do it as a member,
in the organisation where step 5 installed the plugin.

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

## 7. The code-execution domain allowlist (by hand, not needed tonight)

#138 notes that a Team or Enterprise owner can let claude.ai's code-execution sandbox reach Grafana:
**Organization settings > Capabilities > Code execution and file creation**, choose **Package managers and specific
domains**, and add the OTLP gateway's host, such as `otlp-gateway-<zone>.grafana.net`. Add the exact host: whether the
list takes wildcards is not documented.

That alone sends nothing: a skill in claude.ai cannot hold the token, so sending from claude.ai needs its own design
(#138). Leave the allowlist unchanged until that design exists; R45's push in step 5 is the launch route.

## 8. What to record

On **#128**: the HTTP status `scripts/grafana-smoke --apply` printed, and the Loki query that found the record (or
that it was not found). If it was 415, say so: the follow-up chooses between protobuf and a collector.

On **#138**: the route (Claude Code), the destination (Grafana Cloud OTLP gateway), what arrived and when, and
anything that failed, with the `scripts/grafana-smoke --look` output.

On **#11**:
- the route used (Sync from GitHub, or upload), the commit and time the marketplace shows, and the default access
  chosen;
- whether a member's chat loaded the roadmap coach, and whether its readiness script ran in the sandbox (or the error
  it showed);
- adding the marketplace by the repository's address in Claude Code (`scripts/plugin-setup --apply`): whether the
  plugin installed and a session loaded the coach;
- the Claude Code version (`claude --version`) and the date.

On **#129**: pass or fail, and for a fail the coach's exact words or the script's error; whether the Project's
knowledge had other files in it; and whether the coach said where it found the file. Then R46 is marked verified, or
changed to "attach the save file each time" by a pull request.

On **#171**: that Sync from GitHub worked while the repository was private (commit and time), and, after the
repository is public, whether the marketplace still syncs a new merge. If it does not, whether a private fork or the
upload replaces it, and the change to `docs/org-install.md` that says so.
