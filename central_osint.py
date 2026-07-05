import os
import subprocess
import requests
import random
from googlesearch import search
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Input, Button, RichLog, Label, RadioSet, RadioButton

MAJOR_SITES = [
    "linkedin.com/in", "github.com", "facebook.com", 
    "twitter.com", "instagram.com", "reddit.com/user"
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15"
]

class JasonSearchEngine(App):
    """A sleek, modern TUI engine for advanced footprint intelligence gathering."""
    
    TITLE = "JASON'S NAME SEARCH TOOL"
    SUB_TITLE = "NetHunter Deployment Engine Layer"
    
    CSS = """
    Screen {
        background: #121820;
    }
    #sidebar {
        width: 35;
        background: #1a2332;
        border-right: solid #2a3b5c;
        padding: 1;
    }
    #main-panel {
        padding: 1;
    }
    Label {
        margin-top: 1;
        text-style: bold;
        color: #00ffcc;
    }
    Input {
        margin-bottom: 1;
        border: tall #2a3b5c;
        background: #101520;
    }
    Input:focus {
        border: tall #00ffcc;
    }
    Button {
        width: 100%;
        margin-top: 1;
        background: #00ffcc;
        color: #121820;
        text-style: bold;
    }
    RichLog {
        background: #0d1117;
        border: solid #2a3b5c;
        min-height: 15;
    }
    """

    BINDINGS = [
        ("q", "quit", "Exit Console"),
        ("c", "clear_logs", "Clear Output Screen")
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal():
            with Vertical(id="sidebar"):
                yield Label("⚡ ENGINE CAPABILITY")
                with RadioSet(id="module-select"):
                    yield RadioButton("Username Footprint Scan", value=True)
                    yield RadioButton("Real-Name Search")
                    yield RadioButton("Reverse Phone API")
                    yield RadioButton("Deep Web Leak Check")
                
                yield Label("🎯 TARGET DATA INPUT")
                yield Input(placeholder="Username / Name / Phone / Query...", id="input-primary")
                yield Input(placeholder="Last Name (If required)...", id="input-secondary")
                yield Input(placeholder="Not Required...", id="input-tertiary", disabled=True)
                
                yield Button("LAUNCH SEARCH LAYER", variant="success", id="btn-launch")
            
            with Vertical(id="main-panel"):
                yield Label("📟 LIVE ENGINES RESULTS OUTPUT SCREEN")
                yield RichLog(highlight=True, markup=True, id="log-screen")
        yield Footer()

    def on_mount(self) -> None:
        self.log_screen = self.query_one("#log-screen")
        self.log_screen.write("[bold cyan][*] Engine online and listening for target packets...[/bold cyan]\n")

    def action_clear_logs(self) -> None:
        self.log_screen.clear()

    def log_results_to_file(self, target, data_type, results):
        with open("osint_report.txt", "a") as f:
            f.write(f"\n=== TARGET: {target} ({data_type}) ===\n")
            for item in results:
                f.write(f"- {item}\n")
            f.write("="*40 + "\n")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-launch":
            primary = self.query_one("#input-primary").value.strip()
            secondary = self.query_one("#input-secondary").value.strip()
            selected_mode = self.query_one("#module-select").pressed_index
            
            if not primary:
                self.log_screen.write("[bold red][-] Error: Primary input field cannot be blank.[/bold red]")
                return

            self.log_screen.clear()

            if selected_mode == 0:
                self.log_screen.write(f"[bold yellow][*] Spinning up Sherlock system threads for handle: {primary}...[/bold yellow]\n")
                self.run_sherlock_background(primary)
                
            elif selected_mode == 1:
                if not secondary:
                    self.log_screen.write("[bold red][-] Error: Last Name parameter required for real name cross-references.[/bold red]")
                    return
                self.run_real_name_scan(primary, secondary)

            elif selected_mode == 2:
                self.run_phone_lookup_api(primary)

            elif selected_mode == 3:
                self.run_deepweb_leak_api(primary, secondary)

    def run_sherlock_background(self, username):
        try:
            command = ["sherlock", username, "--csv"]
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode == 0:
                self.log_screen.write(f"[bold green][+] Success! Handle intelligence mapped.[/bold green]")
                self.log_screen.write(f"[cyan][+] Record generated: {os.path.abspath(username + '.csv')}[/cyan]")
                self.log_results_to_file(username, "Username Scan", [f"CSV update executed for: {username}"])
            else:
                self.log_screen.write(f"[bold red][-] System exception routing Sherlock: {result.stderr}[/bold red]")
        except Exception as e:
            self.log_screen.write(f"[bold red][-] Failure executing thread: {e}[/bold red]")

    def run_real_name_scan(self, first, last):
        full_name = f"{first} {last}"
        self.log_screen.write(f"[bold yellow][*] Querying network array indexes for name: {full_name}...[/bold yellow]\n")
        
        site_filter = " OR ".join([f"site:{site}" for site in MAJOR_SITES])
        query = f'"{full_name}" ({site_filter})'
        
        try:
            random_agent = random.choice(USER_AGENTS)
            headers = {"User-Agent": random_agent}
            fallback_url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
            
            self.log_screen.write("[bold dim white][*] Routing request past engine layers...[/bold dim white]\n")
            response = requests.get(fallback_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                self.log_screen.write(f"[bold green][+] Handshake verified (Status 200).[/bold green]\n")
                self.log_screen.write(f"[cyan][*] View raw profile hits directly here:[/cyan]\n[green]{fallback_url}[/green]")
                self.log_results_to_file(full_name, "Real Name Scan Link", [fallback_url])
            elif response.status_code == 429:
                self.log_screen.write("[bold red][-] Engine block: Google rate-limited/blocked this connection (429).[/bold red]\n")
                self.log_screen.write("[yellow][!] Suggestion: Rotate connection parameters or use a VPN layer.[/yellow]")
            else:
                self.log_screen.write(f"[bold red][-] Gateway refused connection. Status: {response.status_code}[/bold red]")
                
        except Exception as system_err:
            self.log_screen.write(f"[bold red][-] Network execution failure: {str(system_err)[:60]}[/bold red]")

    def run_phone_lookup_api(self, phone_number):
        self.log_screen.write(f"[bold yellow][*] Connecting to People Data Lookup gateway for: {phone_number}...[/bold yellow]\n")
        url = "https://people-data-lookup.p.rapidapi.com/api/developer/phone"
        headers = {
            "Content-Type": "application/json",
            "x-rapidapi-host": "people-data-lookup.p.rapidapi.com",
            "x-rapidapi-key": "93b7d338a9mshcae7e9ea0771f57p11b181jsn591a101c1326"
        }
        payload = {
            "key": "$2b$10$6Pjg05c2CHnOQDHfe",
            "value": phone_number,
            "lookupId": 56
        }
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=12)
            if response.status_code == 200:
                data = response.json()
                self.log_screen.write("[bold green][+] Packet handshake successful. Response data payload:[/bold green]\n")
                import json
                formatted_json = json.dumps(data, indent=2)
                
                for line in formatted_json.split("\n"):
                    self.log_screen.write(f"[white]{line}[/white]")
                    
                self.log_results_to_file(phone_number, "Reverse Phone API", [formatted_json])
            else:
                self.log_screen.write(f"[bold red][-] Gateway connection error: Status {response.status_code}[/bold red]\n")
                for line in response.text.split("\n"):
                    self.log_screen.write(f"[yellow]{line}[/yellow]")
        except Exception as e:
            self.log_screen.write(f"[bold red][-] Routing connection exception: {e}[/bold red]")

    def run_deepweb_leak_api(self, primary_val, secondary_val):
        url = "https://people-data-lookup.p.rapidapi.com/api/developer/deepweb"
        headers = {
            "Content-Type": "application/json",
            "x-rapidapi-host": "people-data-lookup.p.rapidapi.com",
            "x-rapidapi-key": "93b7d338a9mshcae7e9ea0771f57p11b181jsn591a101c1326"
        }
        
        if secondary_val:
            search_query = f"{primary_val} {secondary_val}"
            lookup_type = "fullname"
        else:
            search_query = primary_val
            lookup_type = "password"

        self.log_screen.write(f"[bold yellow][*] Launching Deep Web leak analysis | Target: {search_query} | Mode: {lookup_type}...[/bold yellow]\n")
        payload = {
            "key": "$2b$10$6Pjg05c2CHnOQDHfe",
            "value": search_query,
            "lookupType": lookup_type,
            "lookupId": 16
        }
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=12)
            if response.status_code == 200:
                data = response.json()
                self.log_screen.write("[bold green][+] Handshake complete. Leak registry data received:[/bold green]\n")
                import json
                formatted_json = json.dumps(data, indent=2)
                
                for line in formatted_json.split("\n"):
                    self.log_screen.write(f"[white]{line}[/white]")
                    
                self.log_results_to_file(search_query, f"Deep Web Leak ({lookup_type})", [formatted_json])
            else:
                self.log_screen.write(f"[bold red][-] Gateway communication failure: Status {response.status_code}[/bold red]\n")
                for line in response.text.split("\n"):
                    self.log_screen.write(f"[yellow]{line}[/yellow]")
        except Exception as e:
            self.log_screen.write(f"[bold red][-] Routing exception: {e}[/bold red]")

if __name__ == "__main__":
    app = JasonSearchEngine()
    app.run()
