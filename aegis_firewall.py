import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
import subprocess
import ctypes
import threading
from pathlib import Path
from datetime import datetime
import ipaddress
import os
import uuid


PURPLE = "#4933CC"
BACKGROUND = "#F2F3F8"
WHITE = "#FFFFFF"
DARK = "#142238"

DATA = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "AEGIS" / "Firewall"
DATA.mkdir(parents=True, exist_ok=True)


def administrator():
    return bool(ctypes.windll.shell32.IsUserAnAdmin())


def powershell(command):
    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "$ErrorActionPreference='Stop'; " + command
        ],
        capture_output=True,
        text=True,
        errors="replace",
        timeout=120,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)

    return result.stdout.strip()


def backup_firewall():
    filename = DATA / (
        "Firewall_Backup_" +
        datetime.now().strftime("%Y%m%d_%H%M%S") +
        "_" + uuid.uuid4().hex[:8] + ".wfw"
    )

    result = subprocess.run(
        ["netsh", "advfirewall", "export", str(filename)],
        capture_output=True,
        text=True,
        timeout=60,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    if result.returncode != 0 or not filename.exists():
        raise RuntimeError("Firewall backup failed. No changes authorized.")

    return str(filename)


class FirewallDashboard:

    def __init__(self, root):
        self.root = root
        self.busy = False

        root.title("AEGIS | Firewall Guardian v2.1")
        root.geometry("1400x850")
        root.minsize(950, 650)
        root.configure(bg=BACKGROUND)

        sidebar = tk.Frame(root, bg=WHITE, width=260)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="AEGIS",
            font=("Segoe UI", 32, "bold"),
            fg=PURPLE,
            bg=WHITE
        ).pack(pady=(35, 5))

        tk.Label(
            sidebar,
            text="FIREWALL GUARDIAN",
            font=("Segoe UI", 11),
            fg="#68778C",
            bg=WHITE
        ).pack(pady=(0, 25))

        main = tk.Frame(root, bg=BACKGROUND)
        main.pack(side="left", fill="both", expand=True, padx=25, pady=20)

        tk.Label(
            main,
            text="Firewall Security Center",
            font=("Segoe UI", 27, "bold"),
            bg=BACKGROUND,
            fg=DARK
        ).pack(anchor="w")

        tk.Label(
            main,
            text="Monitor. Investigate. Repair. Strengthen.",
            font=("Segoe UI", 12),
            bg=BACKGROUND,
            fg="#68778C"
        ).pack(anchor="w", pady=(5, 20))

        banner = tk.Frame(main, bg=PURPLE)
        banner.pack(fill="x", pady=(0, 15))

        tk.Label(
            banner,
            text="AEGIS FIREWALL GUARDIAN",
            font=("Segoe UI", 24, "bold"),
            bg=PURPLE,
            fg=WHITE
        ).pack(anchor="w", padx=25, pady=(25, 5))

        tk.Label(
            banner,
            text="Windows firewall protection and security investigation",
            font=("Segoe UI", 13),
            bg=PURPLE,
            fg=WHITE
        ).pack(anchor="w", padx=25, pady=(0, 25))

        self.status = tk.StringVar(
            value="Administrator mode: " +
            ("Enabled" if administrator() else "Read-only")
        )

        tk.Label(
            main,
            textvariable=self.status,
            bg=WHITE,
            fg=DARK,
            font=("Segoe UI", 12),
            padx=15,
            pady=12
        ).pack(fill="x", pady=(0, 10))

        ip_frame = tk.Frame(main, bg=WHITE)
        ip_frame.pack(fill="x", pady=(0, 10))

        tk.Label(
            ip_frame,
            text="Verified suspicious IP:",
            bg=WHITE,
            font=("Segoe UI", 11)
        ).pack(side="left", padx=10, pady=12)

        self.ip = ttk.Entry(ip_frame)
        self.ip.pack(side="left", fill="x", expand=True, padx=10)

        self.output = ScrolledText(
            main,
            font=("Consolas", 11),
            bg=WHITE,
            fg=DARK,
            wrap="word"
        )
        self.output.pack(fill="both", expand=True)

        buttons = [
            ("Firewall Health Scan", self.health_scan),
            ("Firewall Services", self.services),
            ("Inbound Allow Rules", self.rules),
            ("Active Connections", self.connections),
            ("Threat Detection", self.threat_detection),
            ("Firewall Repair", self.repair),
            ("Firewall Hardening", self.harden),
            ("Block Suspicious IP", self.block_ip),
            ("Firewall Backup", self.backup),
            ("Export Security Report", self.export),
            ("Guided Troubleshooting", self.guide),
            ("Operation Manual", self.manual),
            ("Video Tutorial Center", self.tutorial)
        ]

        for label, command in buttons:
            tk.Button(
                sidebar,
                text=label,
                command=command,
                bg=WHITE,
                fg=DARK,
                activebackground="#E7E3FF",
                relief="flat",
                anchor="w",
                font=("Segoe UI", 11),
                padx=18,
                pady=7,
                cursor="hand2"
            ).pack(fill="x")

        tk.Button(
            sidebar,
            text="Exit Firewall Guardian",
            command=root.destroy,
            bg=PURPLE,
            fg=WHITE,
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            pady=10
        ).pack(side="bottom", fill="x", padx=12, pady=15)

        self.show(
            "AEGIS FIREWALL GUARDIAN\n"
            "=======================\n\n"
            "Select Firewall Health Scan to begin.\n\n"
            "Diagnostic operations are read-only.\n"
            "Repairs require administrator approval.\n"
            "Firewall changes require a successful backup.\n\n"
            "Security alerts require human verification."
        )

    def show(self, content):
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, content)

    def run_task(self, title, task):
        if self.busy:
            messagebox.showinfo("AEGIS", "Please wait for the current task.")
            return

        self.busy = True
        self.status.set(title + " in progress...")
        self.show(title + "\n\nPlease wait...")

        def worker():
            try:
                result = task()
                self.root.after(0, self.finish, title, result, False)
            except Exception as error:
                self.root.after(0, self.finish, title, str(error), True)

        threading.Thread(target=worker, daemon=True).start()

    def finish(self, title, result, failed):
        self.busy = False
        self.status.set(title + (" failed" if failed else " completed"))
        self.show(title.upper() + "\n\n" + str(result))

    def health_scan(self):
        self.run_task(
            "Firewall Health Scan",
            lambda: powershell(
                "Get-NetFirewallProfile -PolicyStore ActiveStore | "
                "Select-Object Name,Enabled,DefaultInboundAction,"
                "DefaultOutboundAction,LogBlocked,LogAllowed | "
                "Format-List | Out-String"
            )
        )

    def services(self):
        self.run_task(
            "Firewall Services",
            lambda: powershell(
                "Get-Service -Name MpsSvc,BFE | "
                "Format-Table Name,Status,StartType -AutoSize | Out-String"
            )
        )

    def rules(self):
        self.run_task(
            "Inbound Allow Rules",
            lambda: powershell(
                "Get-NetFirewallRule -PolicyStore ActiveStore "
                "-Enabled True -Direction Inbound -Action Allow | "
                "Select-Object DisplayName,Profile,Action | "
                "Format-Table -AutoSize | Out-String -Width 220"
            )
        )

    def connections(self):
        self.run_task(
            "Active Connections",
            lambda: powershell(
                "Get-NetTCPConnection -State Established | "
                "Select-Object LocalAddress,LocalPort,"
                "RemoteAddress,RemotePort,OwningProcess | "
                "Format-Table -AutoSize | Out-String -Width 220"
            )
        )

    def threat_detection(self):
        def scan():
            command = (
                "$events = Get-WinEvent -FilterHashtable "
                "@{LogName='Security'; "
                "Id=5152,5157,4946,4947,4948,4950,4954; "
                "StartTime=(Get-Date).AddHours(-24)} "
                "-MaxEvents 100 -ErrorAction SilentlyContinue; "
                "if ($events) { "
                "$events | Select-Object TimeCreated,Id,Message | "
                "Format-List | Out-String "
                "} else { "
                "'No matching events returned. "
                "Check audit settings and permissions.' }"
            )

            return (
                "FIREWALL SECURITY EVENT REVIEW\n\n"
                + powershell(command)
                + "\n\nBlocked traffic and rule changes are indicators,"
                + " not proof of a hacker or successful intrusion."
            )

        self.run_task("Threat Detection", scan)

    def approve(self, description):
        if not administrator():
            messagebox.showwarning(
                "Administrator Required",
                "Close AEGIS and reopen it with administrator privileges."
            )
            return False

        return messagebox.askyesno(
            "Authorize Firewall Change",
            description +
            "\n\nOnly proceed on an authorized computer."
            "\nA firewall backup will be created first."
            "\nNetwork access may be affected."
            "\n\nContinue?"
        )

    def repair(self):
        if not self.approve(
            "Enable Windows Firewall for Domain, Private and Public profiles."
        ):
            return

        def action():
            backup = backup_firewall()

            result = powershell(
                "Set-NetFirewallProfile "
                "-Profile Domain,Private,Public -Enabled True; "
                "Get-NetFirewallProfile -PolicyStore ActiveStore | "
                "Format-Table Name,Enabled | Out-String"
            )

            return "Backup: " + backup + "\n\n" + result

        self.run_task("Firewall Repair", action)

    def harden(self):
        if not self.approve(
            "Enable firewall profiles, block unsolicited inbound traffic "
            "by default, and enable blocked-packet logging. "
            "Existing explicit allow rules remain unchanged."
        ):
            return

        def action():
            backup = backup_firewall()

            result = powershell(
                "Set-NetFirewallProfile "
                "-Profile Domain,Private,Public "
                "-Enabled True -DefaultInboundAction Block "
                "-LogBlocked True -LogMaxSizeKilobytes 16384; "
                "Get-NetFirewallProfile -PolicyStore ActiveStore | "
                "Select-Object Name,Enabled,DefaultInboundAction,"
                "LogBlocked | Format-Table | Out-String"
            )

            return "Backup: " + backup + "\n\n" + result

        self.run_task("Firewall Hardening", action)

    def block_ip(self):
        try:
            address = ipaddress.ip_address(self.ip.get().strip())

            if not address.is_global:
                raise ValueError()

            address = str(address)

        except ValueError:
            messagebox.showerror(
                "Invalid Address",
                "Enter a verified public IPv4 or IPv6 address."
            )
            return

        if not self.approve(
            "Block inbound and outbound traffic for " + address +
            ". Verify that this is not a legitimate service."
        ):
            return

        def action():
            backup = backup_firewall()

            rule_id = uuid.uuid4().hex[:10]

            result = powershell(
                f"New-NetFirewallRule "
                f"-DisplayName 'AEGIS Block {address} In {rule_id}' "
                f"-Direction Inbound -RemoteAddress '{address}' "
                f"-Action Block | Out-Null; "
                f"New-NetFirewallRule "
                f"-DisplayName 'AEGIS Block {address} Out {rule_id}' "
                f"-Direction Outbound -RemoteAddress '{address}' "
                f"-Action Block | Out-Null; "
                f"Get-NetFirewallRule -DisplayName "
                f"'AEGIS Block {address} * {rule_id}' | "
                f"Format-Table DisplayName,Enabled,Action | Out-String"
            )

            return "Backup: " + backup + "\n\n" + result

        self.run_task("Block Suspicious IP", action)

    def backup(self):
        if not administrator():
            messagebox.showwarning(
                "Administrator Required",
                "Administrator privileges are required for firewall backup."
            )
            return

        self.run_task("Firewall Backup", backup_firewall)

    def export(self):
        filename = filedialog.asksaveasfilename(
            initialdir=str(DATA),
            defaultextension=".txt",
            filetypes=[("Text Report", "*.txt")]
        )

        if filename:
            try:
                Path(filename).write_text(
                    "AEGIS FIREWALL SECURITY REPORT\n"
                    + datetime.now().isoformat()
                    + "\n\n"
                    + self.output.get("1.0", tk.END)
                    + "\nHuman review required.",
                    encoding="utf-8"
                )

                messagebox.showinfo("AEGIS", "Report saved successfully.")

            except Exception as error:
                messagebox.showerror("Export Failed", str(error))

    def guide(self):
        self.show(
            "GUIDED FIREWALL TROUBLESHOOTING\n"
            "================================\n\n"
            "STEP 1: Click Firewall Health Scan.\n"
            "Review Domain, Private and Public profiles.\n\n"
            "STEP 2: Click Firewall Services.\n"
            "Check that MpsSvc and BFE are running.\n\n"
            "STEP 3: Click Inbound Allow Rules.\n"
            "Review unfamiliar or unnecessary exceptions.\n\n"
            "STEP 4: Click Active Connections.\n"
            "Investigate unfamiliar remote addresses and processes.\n\n"
            "STEP 5: Click Threat Detection.\n"
            "Review blocked connections and firewall rule changes.\n\n"
            "STEP 6: Export Security Report to preserve findings.\n\n"
            "STEP 7: Obtain administrator approval before repairs.\n\n"
            "STEP 8: Back up firewall settings.\n\n"
            "STEP 9: Apply approved repair or hardening.\n\n"
            "STEP 10: Run Firewall Health Scan again.\n"
            "Verify network access and business applications.\n\n"
            "If a compromise is suspected, contact your security team."
        )

    def manual(self):
        self.show(
            "AEGIS FIREWALL GUARDIAN OPERATION MANUAL\n"
            "========================================\n\n"
            "1. PURPOSE\n"
            "Inspect and manage Windows Defender Firewall.\n\n"
            "2. DIAGNOSTICS\n"
            "Health Scan: Inspect effective firewall profiles.\n"
            "Services: Review essential firewall services.\n"
            "Inbound Rules: Review permitted inbound traffic.\n"
            "Active Connections: Inspect established TCP sessions.\n"
            "Threat Detection: Review recent security events.\n\n"
            "3. REPAIR AND HARDENING\n"
            "Administrator privileges are required.\n"
            "Always obtain authorization before changing settings.\n"
            "AEGIS creates a backup before each approved change.\n"
            "Managed company policies may override local settings.\n\n"
            "4. BACKUP AND RECOVERY\n"
            "Backups are saved in:\n"
            + str(DATA) +
            "\n\n"
            "An authorized administrator can import a verified backup "
            "using Windows Firewall with Advanced Security.\n"
            "Review the impact before restoring a policy.\n\n"
            "5. REPORTING\n"
            "Export findings and retain them securely.\n\n"
            "6. LIMITATIONS\n"
            "AEGIS does not guarantee detection of every attack.\n"
            "An unfamiliar IP address is not proof of malicious activity.\n"
            "This tool does not replace professional incident response."
        )

    def tutorial(self):
        self.show(
            "AEGIS VIDEO TUTORIAL CENTER\n"
            "============================\n\n"
            "LESSON 1: Getting Started\n"
            "Open Firewall Guardian and review administrator status.\n\n"
            "LESSON 2: Firewall Health Scan\n"
            "Select Health Scan and review all three profiles.\n\n"
            "LESSON 3: Investigating Suspicious Activity\n"
            "Review connections, process IDs and security events.\n\n"
            "LESSON 4: Repairing Windows Firewall\n"
            "Back up settings and authorize the repair.\n\n"
            "LESSON 5: Firewall Hardening\n"
            "Review the proposed settings before applying changes.\n\n"
            "LESSON 6: Exporting Security Reports\n"
            "Select Export Security Report and choose a location.\n\n"
            "VIDEO STATUS\n"
            "Written lessons available now.\n"
            "Recorded instructional videos have not yet been added."
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = FirewallDashboard(root)
    root.mainloop()