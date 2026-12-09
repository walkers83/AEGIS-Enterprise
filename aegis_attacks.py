
import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
from attack_intelligence import AttackIntelligenceEngine
import subprocess
import sys
import json
import ipaddress
import threading
import queue
from pathlib import Path


PURPLE = "#5038CC"
BACKGROUND = "#F3F4F8"
WHITE = "#FFFFFF"
DARK = "#182034"
GRAY = "#69778C"


class AegisAttacks:

    def __init__(self, root):
        self.root = root
        self.engine = AttackIntelligenceEngine()
        self.results = queue.Queue()

        root.title("AEGIS | Attack Intelligence v1.0")
        root.geometry("1250x800")
        root.minsize(950, 650)
        root.configure(bg=BACKGROUND)

        self.build_interface()
        self.root.after(100, self.poll_results)

    def build_interface(self):

        sidebar = tk.Frame(
            self.root, bg=WHITE, width=235
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="AEGIS",
            font=("Segoe UI", 30, "bold"),
            fg=PURPLE,
            bg=WHITE
        ).pack(pady=(30, 0))

        tk.Label(
            sidebar,
            text="SECURITY WORKSPACE",
            fg=GRAY,
            bg=WHITE
        ).pack(pady=(0, 30))

        menus = [
            ("Attack Overview", self.overview),
            ("Investigate IP", self.lookup),
            ("Attack History", self.history),
            ("Incident Statistics", self.statistics),
            ("Threat Reputation", self.reputation),
            ("Defensive Actions", self.defense),
            ("Business Policy Report", self.policy),
            ("Digital Forensics",
             lambda: self.launch("aegis_forensics.py")),
            ("Global Intelligence",
             lambda: self.launch("aegis_threats.py")),
            ("Guardian Security",
             lambda: self.launch("aegis_guardian.py")),
            ("Live SOC",
             lambda: self.launch("aegis_active.py")),
            ("Export Report", self.export)
        ]

        for name, command in menus:
            tk.Button(
                sidebar,
                text=name,
                command=command,
                anchor="w",
                padx=18,
                relief="flat",
                bg=WHITE,
                fg=DARK,
                activebackground="#EDE9FF",
                font=("Segoe UI", 11),
                cursor="hand2"
            ).pack(fill="x", pady=3, ipady=5)

        tk.Label(
            sidebar,
            text="ATTACK INTELLIGENCE\nVERSION 1.0",
            bg=WHITE,
            fg=GRAY
        ).pack(side="bottom", pady=20)

        main = tk.Frame(
            self.root, bg=BACKGROUND
        )
        main.pack(
            side="left",
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        tk.Label(
            main,
            text="Attack Intelligence Center",
            font=("Segoe UI", 25, "bold"),
            bg=BACKGROUND,
            fg=DARK
        ).pack(anchor="w")

        tk.Label(
            main,
            text="Investigate network indicators and document security incidents.",
            font=("Segoe UI", 11),
            bg=BACKGROUND,
            fg=GRAY
        ).pack(anchor="w", pady=(3, 18))

        banner = tk.Frame(main, bg=PURPLE)
        banner.pack(fill="x", pady=(0, 15))

        tk.Label(
            banner,
            text="AEGIS ATTACK INTELLIGENCE",
            font=("Segoe UI", 21, "bold"),
            bg=PURPLE,
            fg=WHITE
        ).pack(anchor="w", padx=22, pady=(20, 5))

        tk.Label(
            banner,
            text="Investigate. Understand. Document. Defend.",
            font=("Segoe UI", 12),
            bg=PURPLE,
            fg=WHITE
        ).pack(anchor="w", padx=22, pady=(0, 20))

        search = tk.Frame(main, bg=WHITE)
        search.pack(fill="x", pady=(0, 15))

        tk.Label(
            search,
            text="Observed IP address",
            font=("Segoe UI", 11, "bold"),
            bg=WHITE,
            fg=DARK
        ).pack(anchor="w", padx=15, pady=(12, 5))

        search_row = tk.Frame(search, bg=WHITE)
        search_row.pack(fill="x", padx=15, pady=(0, 15))

        self.ip_entry = tk.Entry(
            search_row,
            font=("Segoe UI", 13),
            relief="solid",
            bd=1
        )
        self.ip_entry.pack(
            side="left", fill="x", expand=True, ipady=7
        )

        self.ip_entry.bind(
            "<Return>", lambda event: self.lookup()
        )

        tk.Button(
            search_row,
            text="Investigate IP",
            command=self.lookup,
            bg=PURPLE,
            fg=WHITE,
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            padx=15
        ).pack(side="left", padx=(10, 0), ipady=5)

        cards = tk.Frame(main, bg=BACKGROUND)
        cards.pack(fill="x", pady=(0, 15))

        self.status = tk.StringVar(value="Ready")

        for index, (label, value) in enumerate([
            ("Intelligence Engine", "Operational"),
            ("Investigation Status", self.status),
            ("Attribution", "Unverified")
        ]):
            cards.columnconfigure(index, weight=1)

            card = tk.Frame(cards, bg=WHITE)
            card.grid(
                row=0, column=index,
                sticky="nsew", padx=4
            )

            tk.Label(
                card,
                text=label,
                bg=WHITE,
                fg=GRAY,
                font=("Segoe UI", 10)
            ).pack(pady=(15, 5))

            options = {
                "textvariable": value
            } if isinstance(value, tk.StringVar) else {
                "text": value
            }

            tk.Label(
                card,
                **options,
                bg=WHITE,
                fg=PURPLE,
                font=("Segoe UI", 16, "bold")
            ).pack(pady=(0, 15))

        tk.Label(
            main,
            text="Investigation Report",
            bg=BACKGROUND,
            fg=DARK,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", pady=(5, 10))

        self.output = ScrolledText(
            main,
            wrap="word",
            font=("Consolas", 11),
            bg=WHITE,
            fg=DARK,
            relief="flat",
            padx=15,
            pady=15
        )
        self.output.pack(fill="both", expand=True)

        self.display(
            "AEGIS ATTACK INTELLIGENCE CENTER\n"
            "================================\n\n"
            "Engine initialized.\n\n"
            "Enter an observed IP address to investigate.\n"
            "Use only authorized security records.\n\n"
            "IP geolocation is approximate and does not "
            "identify a physical attacker or street address.\n"
            "Reputation results require human verification."
        )

    def display(self, data):
        if not isinstance(data, str):
            data = json.dumps(
                data, indent=2, default=str
            )

        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("end", data)
        self.output.configure(state="disabled")

    def address(self):
        try:
            return str(ipaddress.ip_address(
                self.ip_entry.get().strip()
            ))
        except ValueError:
            messagebox.showwarning(
                "Invalid IP",
                "Enter a valid IPv4 or IPv6 address."
            )
            return None

    def execute(self, function, *args):
        try:
            self.display(function(*args))
        except Exception as error:
            messagebox.showerror(
                "AEGIS Error", str(error)
            )

    def overview(self):
        self.execute(self.engine.report)

    def lookup(self):
        address = self.address()

        if not address:
            return

        if self.status.get() == "Investigating":
            return

        if not ipaddress.ip_address(address).is_global:
            self.execute(
                self.engine.classify_ip, address
            )
            return

        approved = messagebox.askyesno(
            "Online Investigation",
            "This lookup may send the entered IP "
            "address to an external intelligence provider.\n\n"
            "Continue?"
        )

        if not approved:
            return

        self.status.set("Investigating")

        def worker():
            try:
                engine = AttackIntelligenceEngine()
                result = engine.lookup_ip(address)
                self.results.put((True, result))
            except Exception as error:
                self.results.put((False, str(error)))

        threading.Thread(
            target=worker, daemon=True
        ).start()

    def poll_results(self):
        try:
            success, result = self.results.get_nowait()

            self.status.set(
                "Completed" if success else "Lookup failed"
            )

            self.display(result)

            if success:
                self.output.configure(state="normal")
                self.output.insert(
                    "end",
                    "\n\nNOTICE: Geographic estimates "
                    "are not proof of attacker identity "
                    "or physical location."
                )
                self.output.configure(state="disabled")

        except queue.Empty:
            pass

        self.root.after(100, self.poll_results)

    def history(self):
        address = self.ip_entry.get().strip()

        if address:
            address = self.address()
            if not address:
                return

        self.execute(
            self.engine.history, address or None
        )

    def statistics(self):
        self.execute(self.engine.statistics)

    def reputation(self):
        address = self.address()

        if address:
            self.execute(
                self.engine.reputation_links, address
            )

    def defense(self):
        self.execute(
            self.engine.defensive_actions
        )

    def policy(self):
        self.execute(
            self.engine.policy_report
        )

    def export(self):
        filename = filedialog.asksaveasfilename(
            title="Export AEGIS Report",
            defaultextension=".txt",
            filetypes=[
                ("Text report", "*.txt")
            ],
            initialfile="AEGIS_Attack_Report.txt"
        )

        if filename:
            try:
                result = self.engine.export_report(
                    filename
                )
                messagebox.showinfo(
                    "Report Exported",
                    str(result or filename)
                )
            except Exception as error:
                messagebox.showerror(
                    "Export Failed", str(error)
                )

    def launch(self, filename):
        path = Path(__file__).resolve().parent / filename

        if path.is_file():
            try:
                subprocess.Popen(
                    [sys.executable, str(path)],
                    cwd=str(path.parent)
                )
            except Exception as error:
                messagebox.showerror(
                    "Launch Failed", str(error)
                )
        else:
            messagebox.showerror(
                "Module Missing", filename
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = AegisAttacks(root)
    root.mainloop()
