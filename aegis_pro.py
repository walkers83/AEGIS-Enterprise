import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
import psutil
import platform
import subprocess
import threading
import queue
from datetime import datetime
from collections import deque

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#080F1C"
PANEL = "#111E30"
SIDEBAR = "#0C1727"
CYAN = "#22D3EE"
GREEN = "#34D399"
PURPLE = "#A78BFA"
GOLD = "#FBBF24"
WHITE = "#F1F5F9"
MUTED = "#94A3B8"


class AegisPro(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AEGIS | Professional Cyber Defense")
        self.geometry("1400x850")
        self.minsize(1000, 650)
        self.configure(fg_color=BG)

        self.font_size = 14
        self.history = deque(maxlen=60)
        self.results = queue.Queue()
        self.request_id = 0
        self.busy = False
        self.page = "Overview"

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(
            self, width=225,
            corner_radius=0,
            fg_color=SIDEBAR
        )
        self.sidebar.grid(
            row=0, column=0, sticky="nsew"
        )
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="A E G I S",
            font=("Segoe UI", 30, "bold"),
            text_color=CYAN
        ).pack(pady=(30, 0))

        ctk.CTkLabel(
            self.sidebar,
            text="CYBER DEFENSE AI",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(pady=(0, 30))

        ctk.CTkLabel(
            self.sidebar,
            text="WORKSPACE",
            text_color=MUTED,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=22)

        modules = [
            ("Overview", self.dashboard),
            ("Defense Center", self.defense),
            ("Network Intelligence", self.network),
            ("AI Analyst", self.analyst),
            ("Incident Response", self.incidents),
            ("Privacy Center", self.privacy),
            ("Cyber Academy", self.academy),
            ("Settings", self.settings)
        ]

        self.nav_buttons = {}

        for name, action in modules:
            button = ctk.CTkButton(
                self.sidebar,
                text=name,
                height=43,
                anchor="w",
                corner_radius=9,
                fg_color="transparent",
                hover_color="#203A53",
                text_color=WHITE,
                font=("Segoe UI", 14),
                command=action
            )
            button.pack(
                fill="x", padx=12, pady=4
            )
            self.nav_buttons[name] = button

        ctk.CTkLabel(
            self.sidebar,
            text="PROFESSIONAL EDITION\nVERSION 0.2",
            text_color=MUTED,
            font=("Segoe UI", 11)
        ).pack(side="bottom", pady=25)

        self.workspace = ctk.CTkFrame(
            self, fg_color=BG,
            corner_radius=0
        )
        self.workspace.grid(
            row=0, column=1, sticky="nsew"
        )

        self.dashboard()
        self.after(1000, self.update_live)
        self.after(100, self.poll_results)

    def clear(self, page):
        self.request_id += 1
        self.page = page

        for widget in self.workspace.winfo_children():
            widget.destroy()

        for name, button in self.nav_buttons.items():
            button.configure(
                fg_color="#173B50"
                if name == page
                else "transparent"
            )

        self.content = ctk.CTkScrollableFrame(
            self.workspace,
            fg_color=BG,
            corner_radius=0
        )
        self.content.pack(
            fill="both", expand=True,
            padx=20, pady=15
        )

    def heading(self, title, subtitle):
        ctk.CTkLabel(
            self.content,
            text=title,
            font=("Segoe UI", 29, "bold"),
            text_color=WHITE
        ).pack(anchor="w", pady=(5, 0))

        ctk.CTkLabel(
            self.content,
            text=subtitle,
            font=("Segoe UI", 13),
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 20))

    def card(self, parent, title, value, color):
        frame = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=16,
            border_width=1,
            border_color="#22364D"
        )

        ctk.CTkLabel(
            frame,
            text=title,
            text_color=MUTED,
            font=("Segoe UI", 12)
        ).pack(anchor="w", padx=20, pady=(18, 5))

        label = ctk.CTkLabel(
            frame,
            text=value,
            text_color=color,
            font=("Segoe UI", 26, "bold")
        )
        label.pack(anchor="w", padx=20, pady=(0, 18))

        return frame, label

    def button(self, text, command):
        ctk.CTkButton(
            self.content,
            text=text,
            command=command,
            height=42,
            corner_radius=10,
            fg_color="#12566D",
            hover_color="#19758F",
            font=("Segoe UI", 14, "bold")
        ).pack(fill="x", pady=5)

    def textbox(self, text=""):
        self.output = ctk.CTkTextbox(
            self.content,
            height=320,
            corner_radius=12,
            fg_color=PANEL,
            text_color=WHITE,
            font=("Segoe UI", self.font_size),
            wrap="word"
        )
        self.output.pack(
            fill="both", expand=True, pady=12
        )
        self.output.insert("1.0", text)

    def show(self, text):
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)

    def dashboard(self):
        self.clear("Overview")
        self.heading(
            "Security Command Center",
            "Intelligent defense. Human-centered security."
        )

        hero = ctk.CTkFrame(
            self.content,
            fg_color="#102C40",
            corner_radius=18,
            border_width=1,
            border_color="#20546B"
        )
        hero.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            hero,
            text="AEGIS DEFENSE WORKSPACE",
            font=("Segoe UI", 23, "bold"),
            text_color=CYAN
        ).pack(anchor="w", padx=25, pady=(24, 5))

        ctk.CTkLabel(
            hero,
            text=(
                f"Endpoint: {platform.node()}  |  "
                f"{platform.system()} {platform.release()}"
            ),
            text_color=WHITE
        ).pack(anchor="w", padx=25)

        ctk.CTkButton(
            hero,
            text="Run Security Assessment",
            command=self.assessment,
            fg_color="#13758B",
            hover_color="#1894AA",
            height=40,
            corner_radius=10
        ).pack(anchor="w", padx=25, pady=20)

        cards = ctk.CTkFrame(
            self.content, fg_color="transparent"
        )
        cards.pack(fill="x", pady=(0, 15))

        for col in range(4):
            cards.grid_columnconfigure(col, weight=1)

        items = [
            ("CPU Usage", "0%", CYAN),
            ("Memory Usage", "0%", PURPLE),
            ("Processes", "--", GREEN),
            ("Security Checks", "Ready", GOLD)
        ]

        self.metrics = []

        for index, item in enumerate(items):
            frame, label = self.card(cards, *item)
            frame.grid(
                row=0, column=index,
                sticky="nsew", padx=5
            )
            self.metrics.append(label)

        graph_panel = ctk.CTkFrame(
            self.content,
            fg_color=PANEL,
            corner_radius=16
        )
        graph_panel.pack(fill="x", pady=10)

        ctk.CTkLabel(
            graph_panel,
            text="Live System Activity",
            font=("Segoe UI", 18, "bold"),
            text_color=WHITE
        ).pack(anchor="w", padx=20, pady=(15, 0))

        ctk.CTkLabel(
            graph_panel,
            text="CPU utilization | Last 60 samples",
            text_color=MUTED
        ).pack(anchor="w", padx=20)

        self.graph = tk.Canvas(
            graph_panel,
            height=180,
            bg=PANEL,
            highlightthickness=0
        )
        self.graph.pack(
            fill="x", padx=20, pady=15
        )

        intelligence = ctk.CTkFrame(
            self.content,
            fg_color="#1A203A",
            corner_radius=16
        )
        intelligence.pack(fill="x", pady=10)

        ctk.CTkLabel(
            intelligence,
            text="AEGIS INTELLIGENCE",
            font=("Segoe UI", 19, "bold"),
            text_color=PURPLE
        ).pack(anchor="w", padx=20, pady=(18, 5))

        ctk.CTkLabel(
            intelligence,
            text="Investigate incidents and understand security risks.",
            text_color=WHITE
        ).pack(anchor="w", padx=20)

        ctk.CTkButton(
            intelligence,
            text="Open Analyst Workspace",
            command=self.analyst,
            fg_color="#574B91",
            hover_color="#7161B2",
            height=38
        ).pack(anchor="w", padx=20, pady=18)

    def update_live(self):
        cpu = psutil.cpu_percent()
        memory = psutil.virtual_memory().percent
        self.history.append(cpu)

        if self.page == "Overview":
            self.metrics[0].configure(
                text=f"{cpu:.0f}%"
            )
            self.metrics[1].configure(
                text=f"{memory:.0f}%"
            )
            self.metrics[2].configure(
                text=str(len(psutil.pids()))
            )
            self.draw_graph()

        self.after(1000, self.update_live)

    def draw_graph(self):
        canvas = self.graph
        canvas.delete("all")

        width = max(canvas.winfo_width(), 100)
        height = 180

        for value in [0, 25, 50, 75, 100]:
            y = 10 + (100 - value) * 1.5
            canvas.create_line(
                40, y, width - 10, y,
                fill="#26384D", dash=(3, 4)
            )
            canvas.create_text(
                18, y,
                text=str(value),
                fill=MUTED,
                font=("Segoe UI", 9)
            )

        points = []

        for index, value in enumerate(self.history):
            x = 40 + index * (width - 55) / 59
            y = 10 + (100 - value) * 1.5
            points.extend([x, y])

        if len(points) >= 4:
            canvas.create_line(
                *points,
                fill=CYAN,
                width=3
            )

    def run_check(self, title, command):
        if self.busy:
            self.show(
                "A security check is already running. "
                "Please wait and try again."
            )
            return

        self.busy = True
        self.request_id += 1
        request = self.request_id

        self.show(title + "\n\nRunning check...")

        def worker():
            try:
                result = subprocess.run(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-NonInteractive",
                        "-Command",
                        "$ErrorActionPreference='Stop'; "
                        + command
                    ],
                    capture_output=True,
                    text=True,
                    errors="replace",
                    timeout=45,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )

                if result.returncode != 0:
                    report = (
                        "Check failed:\n"
                        + result.stderr
                    )
                else:
                    report = (
                        result.stdout.strip()
                        or "No results returned."
                    )

            except Exception as error:
                report = str(error)

            self.results.put(
                (request, title, report)
            )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def poll_results(self):
        try:
            while True:
                request, title, report = (
                    self.results.get_nowait()
                )
                self.busy = False

                if request == self.request_id:
                    self.show(
                        title + "\n\n" + report
                    )

        except queue.Empty:
            pass

        self.after(100, self.poll_results)

    def defense(self):
        self.clear("Defense Center")
        self.heading(
            "Defense Center",
            "Inspect your existing Windows security controls."
        )

        self.button(
            "Inspect Windows Firewall",
            lambda: self.run_check(
                "FIREWALL STATUS",
                "Get-NetFirewallProfile | "
                "Select Name,Enabled | Format-Table"
            )
        )

        self.button(
            "Inspect Microsoft Defender",
            lambda: self.run_check(
                "DEFENDER STATUS",
                "Get-MpComputerStatus | "
                "Select AntivirusEnabled,"
                "RealTimeProtectionEnabled,"
                "AntivirusSignatureLastUpdated | Format-List"
            )
        )

        self.button(
            "Review Defender Threat History",
            lambda: self.run_check(
                "THREAT HISTORY",
                "Get-MpThreatDetection | "
                "Select-Object -First 30 | Format-List"
            )
        )

        self.textbox(
            "Select a security assessment above.\n\n"
            "These checks do not modify system protection."
        )

        self.button("Export Security Report", self.export)

    def assessment(self):
        self.defense()

        self.run_check(
            "AEGIS SECURITY ASSESSMENT",
            "Get-NetFirewallProfile | "
            "Select Name,Enabled | Format-Table; "
            "Get-MpComputerStatus | "
            "Select AntivirusEnabled,"
            "RealTimeProtectionEnabled | Format-List"
        )

    def network(self):
        self.clear("Network Intelligence")
        self.heading(
            "Network Intelligence",
            "Inspect established network connections."
        )

        self.button(
            "Refresh Active Connections",
            lambda: self.run_check(
                "NETWORK CONNECTIONS",
                "Get-NetTCPConnection -State Established | "
                "Select LocalAddress,LocalPort,"
                "RemoteAddress,RemotePort,"
                "OwningProcess | Format-Table -AutoSize"
            )
        )

        self.textbox(
            "Inspect active connections to review "
            "network activity.\n\n"
            "A connection alone does not indicate malware."
        )

        self.button("Export Network Report", self.export)

    def analyst(self):
        self.clear("AI Analyst")
        self.heading(
            "AEGIS Intelligence",
            "Incident analysis workspace | Rule-based preview"
        )

        self.textbox(
            "Enter an incident description here."
        )

        self.button(
            "Analyze Incident",
            self.analyze
        )
        self.button("Export Analysis", self.export)

    def analyze(self):
        incident = self.output.get("1.0", "end").strip()
        content = incident.lower()

        if "ransomware" in content or "encrypted" in content:
            category = "Possible ransomware"
            response = (
                "Confirm suspicious file changes.\n"
                "Isolate affected devices when authorized.\n"
                "Preserve evidence and notify the SOC."
            )

        elif "phishing" in content or "suspicious email" in content:
            category = "Possible phishing"
            response = (
                "Do not open suspicious links.\n"
                "Preserve the original email.\n"
                "Report it to the security team."
            )

        elif "malware" in content or "virus" in content:
            category = "Possible malware"
            response = (
                "Review endpoint protection alerts.\n"
                "Preserve relevant logs.\n"
                "Escalate for authorized containment."
            )

        else:
            category = "Requires investigation"
            response = (
                "Identify affected systems.\n"
                "Collect relevant evidence.\n"
                "Determine scope and potential impact."
            )

        self.show(
            "AEGIS INCIDENT ANALYSIS\n\n"
            f"Possible category: {category}\n\n"
            "RECOMMENDED ACTIONS\n"
            + response
            + "\n\nORIGINAL INCIDENT\n"
            + incident
            + "\n\nRule-based guidance, not a verified diagnosis."
        )

    def incidents(self):
        self.clear("Incident Response")
        self.heading(
            "Incident Response",
            "Document, investigate and organize security events."
        )

        self.textbox(
            "INCIDENT REPORT\n\n"
            f"Date: {datetime.now():%Y-%m-%d}\n\n"
            "Incident title:\n\n"
            "Affected systems:\n\n"
            "Severity:\n\n"
            "Description:\n\n"
            "Evidence:\n\n"
            "Containment actions:\n\n"
            "Recovery actions:\n\n"
            "Final findings:\n"
        )

        self.button("Save Incident Report", self.export)

    def privacy(self):
        self.clear("Privacy Center")
        self.heading(
            "Privacy & Identity",
            "Review local accounts and privileged access."
        )

        self.button(
            "Inspect Local Accounts",
            lambda: self.run_check(
                "LOCAL ACCOUNTS",
                "Get-LocalUser | "
                "Select Name,Enabled,LastLogon | Format-Table"
            )
        )

        self.button(
            "Inspect Local Administrators",
            lambda: self.run_check(
                "ADMINISTRATOR REVIEW",
                "Get-LocalGroupMember "
                "-SID 'S-1-5-32-544' | Format-Table"
            )
        )

        self.textbox(
            "Review accounts and administrator privileges.\n\n"
            "Account presence alone does not establish "
            "unauthorized access."
        )

        self.button("Export Privacy Report", self.export)

    def academy(self):
        self.clear("Cyber Academy")
        self.heading(
            "AEGIS Cyber Academy",
            "Develop practical cybersecurity response skills."
        )

        scenarios = {
            "Ransomware": (
                "Files suddenly become inaccessible.",
                "Confirm scope, isolate when authorized, "
                "preserve evidence and notify the SOC."
            ),
            "Phishing": (
                "An employee receives a suspicious login email.",
                "Avoid links, preserve the message and report it."
            ),
            "Malware": (
                "Endpoint protection reports a suspicious file.",
                "Review the alert, preserve logs and escalate."
            ),
            "Privileged Access": (
                "An unexpected administrator account appears.",
                "Verify authorization and review audit records."
            )
        }

        def lesson(name):
            situation, response = scenarios[name]
            self.show(
                f"TRAINING SCENARIO: {name}\n\n"
                f"SITUATION\n{situation}\n\n"
                f"RECOMMENDED RESPONSE\n{response}\n\n"
                "Simulation only. No system changes."
            )

        for name in scenarios:
            self.button(
                name + " Training",
                lambda n=name: lesson(n)
            )

        self.textbox(
            "Choose a scenario to begin your training."
        )

    def settings(self):
        self.clear("Settings")
        self.heading(
            "Personalize AEGIS",
            "Make your professional workspace your own."
        )

        ctk.CTkLabel(
            self.content,
            text="Workspace appearance",
            text_color=WHITE,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", pady=10)

        ctk.CTkOptionMenu(
            self.content,
            values=["Dark", "Light", "System"],
            command=ctk.set_appearance_mode
        ).pack(anchor="w", pady=10)

        ctk.CTkLabel(
            self.content,
            text="Interface scaling",
            text_color=WHITE
        ).pack(anchor="w", pady=10)

        ctk.CTkOptionMenu(
            self.content,
            values=["100%", "110%", "125%", "150%"],
            command=lambda value: ctk.set_widget_scaling(
                int(value.replace("%", "")) / 100
            )
        ).pack(anchor="w", pady=10)

        ctk.CTkLabel(
            self.content,
            text="Report text size",
            text_color=WHITE
        ).pack(anchor="w", pady=10)

        slider = ctk.CTkSlider(
            self.content,
            from_=12,
            to=26,
            number_of_steps=14,
            command=lambda value: setattr(
                self, "font_size", int(value)
            )
        )
        slider.set(self.font_size)
        slider.pack(fill="x", pady=10)

        ctk.CTkLabel(
            self.content,
            text=(
                "AEGIS Professional Edition v0.2\n"
                "Local security monitoring prototype"
            ),
            text_color=MUTED
        ).pack(anchor="w", pady=25)

    def export(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile="AEGIS_Security_Report.txt",
            filetypes=[("Text report", "*.txt")]
        )

        if path:
            try:
                with open(path, "w", encoding="utf-8") as file:
                    file.write(
                        self.output.get("1.0", "end")
                    )
                self.title("AEGIS | Report saved")
            except OSError as error:
                self.title(f"AEGIS | Save failed: {error}")


if __name__ == "__main__":
    app = AegisPro()
    app.mainloop()
