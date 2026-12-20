"""What the owner's Grafana scripts (grafana-smoke, plugin-setup) share: where the destination comes from, and how a
secret stays off the screen.

The destination is read from the environment, in the plugin's own form or as Grafana Cloud's parts:
  CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT, CLAUDE_PLUGIN_OPTION_OTLP_HEADERS   exactly what the plugin's hook receives
  GRAFANA_OTLP_ENDPOINT, GRAFANA_INSTANCE_ID, GRAFANA_OTLP_TOKEN          the stack's OTLP endpoint, instance id, and
                                                                         an access policy token with logs:write
A token left unset is asked for with a hidden prompt, and only when a step is about to use it.
"""

import base64
import importlib.util
import json
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SENDER = ROOT / "plugin" / "scripts" / "send_scores.py"


class Refusal(Exception):
    pass


def load_sender():
    """The plugin's own sender, loaded from where it ships, so the scripts send exactly what the hook sends."""
    sys.dont_write_bytecode = True  # a cache file inside the plugin folder would ship with it
    spec = importlib.util.spec_from_file_location("send_scores", SENDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def basic_auth(user, token):
    return "Basic " + base64.b64encode(f"{user}:{token}".encode()).decode("ascii")


class Masked:
    """Remembers the secrets a run has handled, to take them out of anything it prints."""

    def __init__(self):
        self.secrets = []

    def redact(self, text):
        for secret in sorted(filter(None, self.secrets), key=len, reverse=True):
            text = text.replace(secret, "<hidden>")
        return text


class Destination(Masked):
    """The endpoint and the plugin's headers setting. The setting stays None until a step needs it and may ask."""

    def __init__(self, environ):
        super().__init__()
        self.environ = environ
        self.endpoint = (environ.get("CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT") or environ.get("GRAFANA_OTLP_ENDPOINT") or "").strip()
        if not self.endpoint:
            raise Refusal("set GRAFANA_OTLP_ENDPOINT to the stack's OTLP endpoint, ending in /otlp (or CLAUDE_PLUGIN_OPTION_OTLP_ENDPOINT)")
        self.instance_id = (environ.get("GRAFANA_INSTANCE_ID") or "").strip()
        self.setting = environ.get("CLAUDE_PLUGIN_OPTION_OTLP_HEADERS")
        if self.setting is None and not self.instance_id:
            raise Refusal("set GRAFANA_INSTANCE_ID to the stack's OTLP instance id (or CLAUDE_PLUGIN_OPTION_OTLP_HEADERS)")

    def headers_setting(self, ask):
        """The plugin's otlp_headers value, or None in a dry run that has no token to hand."""
        if self.setting is None:
            token = self.environ.get("GRAFANA_OTLP_TOKEN") or (ask("Grafana access policy token with logs:write (hidden): ") if ask else "")
            if not token:
                return None
            auth = basic_auth(self.instance_id, token.strip())
            self.secrets += [token.strip(), auth, urllib.parse.quote(auth, safe="")]
            self.setting = "Authorization=" + urllib.parse.quote(auth, safe="")
        self.secrets.append(self.setting)
        return self.setting

    def shown_headers(self, sender, ask=None):
        """Header names with every value hidden, for printing."""
        setting = self.headers_setting(ask)
        if setting is None:
            return {"Authorization": "<hidden: built from GRAFANA_INSTANCE_ID and the token, asked for under --apply>"}
        return {name: f"<hidden, {len(value)} characters>" for name, value in sender.headers_from(setting).items()}


def plugin_id():
    """<plugin>@<marketplace>, read from the marketplace file so no script spells the names."""
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    return f"{marketplace['plugins'][0]['name']}@{marketplace['name']}"
