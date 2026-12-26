"""OSINT Footprint Tool: audit your own footprint, or a consenting person's."""
import json
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

import requests
from rich.text import Text
from textual import work
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Checkbox, Footer, Header, Input, Label, RadioButton, RadioSet, RichLog

REPORT_DIR = Path.home() / ".osint-footprint"
MAJOR_SITES = ["linkedin.com/in", "github.com", "facebook.com",
               "twitter.com", "x.com", "instagram.com", "reddit.com/user"]
PHONE_HOST = "people-data-lookup.p.rapidapi.com"
MODES = ["username", "name", "phone", "email"]
HINTS = {
    "username": "Username",
    "name": "First and last name",
    "phone": "Phone number",
    "email": "Email address",
}


def valid_input(mode: str, value: str) -> bool:
    patterns = {
        "username": r"[A-Za-z0-9_.][A-Za-z0-9_.-]{0,38}",  # no leading "-": it would be read as an option
        "name": r"[^\W\d_][\w'.-]*( [\w'.-]+)+",
        "phone": r"\+?[\d\s().-]{7,20}",
        "email": r"[^@\s]+@[^@\s]+\.[^@\s]+",
    }
    return re.fullmatch(patterns[mode], value) is not None


def name_search_url(full_name: str) -> str:
    sites = " OR ".join(f"site:{site}" for site in MAJOR_SITES)
    return "https://www.google.com/search?q=" + quote(f'"{full_name}" ({sites})')


def require_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(f"Set the {name} environment variable first (see README).")
    return value


def username_scan(username: str) -> str:
    if not shutil.which("sherlock"):
        raise RuntimeError("Sherlock is not installed. Run: pip install -r requirements.txt")
    result = subprocess.run(["sherlock", username, "--csv", "--print-found", "--no-color"],
                            cwd=REPORT_DIR, capture_output=True, text=True, timeout=600)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "Sherlock failed.")
    return result.stdout.strip() or "No profiles found."


def phone_lookup(number: str) -> str:
    response = requests.post(
        f"https://{PHONE_HOST}/api/developer/phone",
        headers={"x-rapidapi-host": PHONE_HOST, "x-rapidapi-key": require_env("RAPIDAPI_KEY")},
        json={"key": require_env("PEOPLE_DATA_KEY"), "value": number, "lookupId": 56},
        timeout=15)
    response.raise_for_status()
    return json.dumps(response.json(), indent=2)


def breach_check(email: str) -> str:
    response = requests.get(
        f"https://haveibeenpwned.com/api/v3/breachedaccount/{quote(email, safe='')}",
        headers={"hibp-api-key": require_env("HIBP_API_KEY"), "user-agent": "osint-footprint-tool"},
        params={"truncateResponse": "false"}, timeout=15)
    if response.status_code == 404:
        return "No breaches found for this address."
    response.raise_for_status()
    return "\n".join(
        f"{b['Name']} ({b.get('BreachDate', 'date unknown')}): {', '.join(b.get('DataClasses', []))}"
        for b in response.json())


LOOKUPS = {"username": username_scan, "name": name_search_url, "phone": phone_lookup, "email": breach_check}


def save_report(mode: str, target: str, result: str) -> Path:
    REPORT_DIR.mkdir(mode=0o700, exist_ok=True)
    path = REPORT_DIR / "osint_report.txt"
    path.touch(mode=0o600, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(f"\n=== {datetime.now():%Y-%m-%d %H:%M} {mode}: {target} ===\n{result}\n")
    return path


class FootprintApp(App):
    TITLE = "OSINT Footprint Tool"
    SUB_TITLE = "Authorized audits only"
    CSS = """
    #sidebar { width: 42; padding: 1; border-right: solid $primary; }
    #main-panel { padding: 1; }
    Label { margin-top: 1; text-style: bold; }
    Button { width: 100%; margin-top: 1; }
    """
    BINDINGS = [("ctrl+q", "quit", "Quit"), ("ctrl+l", "clear_log", "Clear output")]

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with VerticalScroll(id="sidebar"):
                yield Label("Lookup type")
                with RadioSet(id="mode"):
                    yield RadioButton("Username footprint", value=True)
                    yield RadioButton("Real-name search link")
                    yield RadioButton("Reverse phone lookup")
                    yield RadioButton("Email breach check")
                yield Label("Target")
                yield Input(placeholder=HINTS["username"], id="target")
                yield Checkbox("This is me, or I have their consent", id="consent")
                yield Button("Run", variant="success", id="run")
            with Vertical(id="main-panel"):
                yield RichLog(wrap=True, id="log")
        yield Footer()

    def say(self, message: str, style: str = "") -> None:
        self.query_one("#log", RichLog).write(Text(message, style=style))

    def action_clear_log(self) -> None:
        self.query_one("#log", RichLog).clear()

    def on_radio_set_changed(self, event: RadioSet.Changed) -> None:
        self.query_one("#target", Input).placeholder = HINTS[MODES[event.index]]
        self.query_one("#consent", Checkbox).value = False

    def on_input_changed(self, event: Input.Changed) -> None:
        self.query_one("#consent", Checkbox).value = False  # consent applies to one target

    def on_button_pressed(self, event: Button.Pressed) -> None:
        mode = MODES[self.query_one("#mode", RadioSet).pressed_index]
        target = self.query_one("#target", Input).value.strip()
        if not valid_input(mode, target):
            self.say(f"Enter a valid value: {HINTS[mode]}.", "bold red")
        elif not self.query_one("#consent", Checkbox).value:
            self.say("Tick the consent box first.", "bold red")
        else:
            event.button.disabled = True
            self.say(f"Running {mode} lookup...", "bold yellow")
            self.run_lookup(mode, target)

    @work(thread=True)
    def run_lookup(self, mode: str, target: str) -> None:
        try:
            REPORT_DIR.mkdir(mode=0o700, exist_ok=True)
            result = LOOKUPS[mode](target)
            path = save_report(mode, target, result)
            self.call_from_thread(self.say, result)
            self.call_from_thread(self.say, f"Saved to {path}", "green")
        except Exception as e:
            self.call_from_thread(self.say, f"Error: {e}", "bold red")
        finally:
            self.call_from_thread(setattr, self.query_one("#run", Button), "disabled", False)


if __name__ == "__main__":
    FootprintApp().run()
