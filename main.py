import tkinter as tk
from tkinter import filedialog
import subprocess
import threading
import platform
from datetime import datetime

BG = "#08111F"
PANEL = "#132238"
ACCENT = "#38BDF8"
TEXT = "#F1F5F9"


class Aegis:

    def __init__(self, root):
        self.root = root
        self.root.title("AEGIS Cyber Defense AI")
        self.root.geometry("1200x800")
        self.root.configure(bg=BG)

        self.font_size = 13

        header = tk.Frame(root, bg=BG)
        header.pack(fill="x", padx=25, pady=20)

        tk.Label(
            header,
            text="AEGIS CYBER DEFENSE AI",
            font=("Segoe UI", 26, "bold"),
            bg=BG, fg=ACCENT
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Security Operations | Incident Response | Training",
            font=("Segoe UI", 12),
            bg=BG, fg=TEXT
        ).pack(anchor="w")

        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=20, pady=10)

        sidebar = tk.Frame(body, bg=PANEL, width=260)
        sidebar.pack(side="left", fill="y", padx=(0, 15))

        self.output = tk.Text(
            body,
            bg=PANEL,
            fg=TEXT,
            insertbackground=TEXT,
            font=("Segoe UI", self.font_size),
            wrap="word",
            padx=20,
            pady=20
        )
        self.output.pack(side="right", fill="both", expand=True)

        modules = [
            ("SOC Dashboard", self.dashboard),
            ("Firewall Status", self.firewall),
            ("Malware Protection", self.defender),
            ("Network Monitor", self.network),
            ("Incident Analyzer", self.incident),
            ("Privacy Protection", self.privacy),
            ("Ransomware Training", self.training),
            ("Export Report", self.export),
            ("Increase Text Size", self.increase_text),
            ("Decrease Text Size", self.decrease_text)
        ]

        for name, action in modules:
            tk.Button(
                sidebar,
                text=name,
                command=action,
                font=("Segoe UI", 12),
                bg=PANEL,
                fg=TEXT,
                activebackground="#245075",
                activeforeground=TEXT,
                relief="flat",
                anchor="w",
                padx=15,
                pady=12,
                width=23
            ).pack(fill="x", padx=5, pady=3)

        self.status = tk.Label(
            root,
            text="AEGIS | Local Security Workspace",
            bg=BG,
            fg=ACCENT,
            font=("Segoe UI", 11)
        )
        self.status.pack(fill="x", pady=10)

        self.dashboard()

    def show(self, text):
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, text)

    def dashboard(self):
        self.show(
            "SECURITY OPERATIONS CENTER\n\n"
            "Welcome to AEGIS Cyber Defense AI.\n\n"
            f"Computer: {platform.node()}\n"
            f"Operating system: {platform.system()}\n"
            f"Version: {platform.release()}\n"
            f"Time: {datetime.now():%Y-%m-%d %H:%M:%S}\n\n"
            "SECURITY MODULES\n\n"
            "Firewall status: Awaiting check\n"
            "Malware protection: Awaiting check\n"
            "Network monitoring: Available\n"
            "Incident analysis: Manual workspace\n"
            "Training center: Available\n\n"
            "Select a module to begin.\n\n"
            "This version performs read-only security checks."
        )

    def run_check(self, title, command):
        self.show(title + "\n\nRunning security check...")

        def worker():
            try:
                result = subprocess.run(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-NonInteractive",
                        "-Command",
                        command
                    ],
                    capture_output=True,
                    text=True,
                    errors="replace",
                    timeout=30,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )

                if result.returncode != 0:
                    report = (
                        "Check could not be completed.\n"
                        + result.stderr
                    )
                else:
                    report = (
                        result.stdout.strip()
                        or "No information returned."
                    )

            except Exception as error:
                report = f"Security check error: {error}"

            self.root.after(
                0,
                lambda: self.show(title + "\n\n" + report)
            )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def firewall(self):
        self.run_check(
            "WINDOWS FIREWALL STATUS",
            "Get-NetFirewallProfile | "
            "Select-Object Name,Enabled | "
            "Format-Table -AutoSize"
        )

    def defender(self):
        self.run_check(
            "MICROSOFT DEFENDER STATUS",
            "Get-MpComputerStatus | "
            "Select-Object AntivirusEnabled,"
            "RealTimeProtectionEnabled,"
            "AntivirusSignatureLastUpdated | "
            "Format-List"
        )

    def network(self):
        self.run_check(
            "ACTIVE NETWORK CONNECTIONS",
            "Get-NetTCPConnection -State Established | "
            "Select-Object LocalAddress,LocalPort,"
            "RemoteAddress,RemotePort,OwningProcess | "
            "Format-Table -AutoSize"
        )

    def incident(self):
        self.show(
            "INCIDENT ANALYSIS WORKSPACE\n\n"
            "Enter your incident details below.\n\n"
            "Incident name:\n\n"
            "Affected device:\n\n"
            "What happened:\n\n"
            "Evidence collected:\n\n"
            "Potential impact:\n\n"
            "Recommended response:\n\n"
            "1. Identify the affected systems.\n"
            "2. Assess the severity.\n"
            "3. Preserve evidence.\n"
            "4. Notify authorized security personnel.\n"
            "5. Document containment and recovery.\n"
        )

    def privacy(self):
        self.run_check(
            "LOCAL USER ACCOUNT REVIEW",
            "Get-LocalUser | "
            "Select-Object Name,Enabled,LastLogon | "
            "Format-Table -AutoSize"
        )

    def training(self):
        self.show(
            "AEGIS CYBERSECURITY ACADEMY\n\n"
            "SIMULATED INCIDENT: RANSOMWARE\n\n"
            "An employee reports that multiple files "
            "have become inaccessible.\n\n"
            "Possible threat:\n"
            "Ransomware infection.\n\n"
            "RESPONSE CHECKLIST\n\n"
            "[ ] Confirm the affected device.\n"
            "[ ] Isolate it when authorized.\n"
            "[ ] Preserve logs and evidence.\n"
            "[ ] Notify the security team.\n"
            "[ ] Investigate the source.\n"
            "[ ] Verify clean backups.\n"
            "[ ] Recover and document the incident.\n\n"
            "This is a training simulation."
        )

    def export(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text reports", "*.txt")],
            initialfile="Aegis_Report.txt"
        )

        if path:
            try:
                with open(path, "w", encoding="utf-8") as file:
                    file.write(
                        self.output.get("1.0", tk.END)
                    )
                self.status.config(text="Report saved successfully.")
            except OSError as error:
                self.status.config(text=f"Save failed: {error}")

    def increase_text(self):
        self.font_size = min(28, self.font_size + 2)
        self.output.config(
            font=("Segoe UI", self.font_size)
        )

    def decrease_text(self):
        self.font_size = max(10, self.font_size - 2)
        self.output.config(
            font=("Segoe UI", self.font_size)
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = Aegis(root)
    root.mainloop()
