import tkinter as tk
from tkinter import messagebox
from pathlib import Path
import subprocess
import sys
from datetime import datetime

BASE = Path(__file__).resolve().parent

PURPLE = "#4935CC"
DARK = "#142033"
BG = "#F2F4F9"
WHITE = "#FFFFFF"
GRAY = "#718096"

MODULES = [
    ("Security Operations Center", "aegis_unified.py",
     "Central security operations workspace"),

    ("Live Network Monitoring", "aegis_sentinel.py",
     "Monitor network activity and security events"),

    ("Active Defense", "aegis_active.py",
     "Manage defensive security operations"),

    ("Global Intelligence", "aegis_intelligence.py",
     "Research global security intelligence"),

    ("Threat Intelligence", "aegis_threats.py",
     "Analyze potential cybersecurity threats"),

    ("Attack Investigation", "aegis_attacks.py",
     "Investigate IP addresses and incidents"),

    ("Digital Forensics", "aegis_forensics.py",
     "Examine and document digital evidence"),

    ("Guardian Security", "aegis_guardian.py",
     "Access endpoint security tools"),

    ("Business Compliance", "aegis_compliance.py",
     "Governance, risk and compliance"),

    ("AI Report Studio", "aegis_reports.py",
     "Generate and export professional reports"),

    ("AEGIS Professional", "aegis_pro.py",
     "Professional cybersecurity workspace"),
        ("Firewall Guardian", "aegis_firewall.py",
     "Firewall detection, repair and hardening"),

    ("Training & Support", "aegis_training.py",
     "Operation manual, video tutorials and guided training"),
]


class AegisEnterprise:

    def __init__(self, root):
        self.root = root
        self.processes = {}

        root.title("AEGIS | Enterprise Security v2.0")
        root.geometry("1400x900")
        root.configure(bg=BG)

        if sys.platform == "win32":
            root.state("zoomed")

        self.build()
        self.refresh()

    def launch(self, filename):
        path = BASE / filename

        if not path.is_file():
            messagebox.showerror(
                "Module unavailable",
                f"File not found: {filename}"
            )
            return

        process = self.processes.get(filename)

        if process and process.poll() is None:
            messagebox.showinfo(
                "AEGIS",
                "This module is already running."
            )
            return

        try:
            self.processes[filename] = subprocess.Popen(
                [sys.executable, str(path)],
                cwd=str(BASE)
            )
            self.log(f"Launch requested: {filename}")
            self.refresh()

        except Exception as error:
            messagebox.showerror(
                "Launch error", str(error)
            )

    def log(self, message):
        stamp = datetime.now().strftime("%H:%M:%S")
        self.activity.insert(
            "end", f"[{stamp}] {message}\n"
        )
        self.activity.see("end")

    def refresh(self):
        available = sum(
            (BASE / item[1]).is_file()
            for item in MODULES
        )

        running = sum(
            p.poll() is None
            for p in self.processes.values()
        )

        self.available_label.config(
            text=str(available)
        )
        self.running_label.config(
            text=str(running)
        )
        self.clock.config(
            text=datetime.now().strftime(
                "%B %d, %Y | %I:%M:%S %p"
            )
        )

        for filename, label in self.status_labels.items():
            process = self.processes.get(filename)

            if process and process.poll() is None:
                status = "Running"
                color = "#16834B"

            elif process and process.returncode != 0:
                status = f"Exited: {process.returncode}"
                color = "#B42318"

            elif (BASE / filename).is_file():
                status = "Available"
                color = PURPLE

            else:
                status = "Missing"
                color = "#B42318"

            label.config(text=status, fg=color)

        if not getattr(self, "timer_started", False):
            self.timer_started = True
            self.tick()

    def tick(self):
        self.refresh()
        self.root.after(2000, self.tick)

    def build(self):
        sidebar = tk.Frame(
            self.root, bg=WHITE, width=245
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="AEGIS",
            font=("Segoe UI", 32, "bold"),
            fg=PURPLE, bg=WHITE
        ).pack(pady=(25, 0))

        tk.Label(
            sidebar,
            text="ENTERPRISE SECURITY",
            font=("Segoe UI", 10),
            fg=GRAY, bg=WHITE
        ).pack(pady=(0, 25))

        for name, filename, description in MODULES:
            tk.Button(
                sidebar,
                text=name,
                anchor="w",
                bg=WHITE,
                fg=DARK,
                relief="flat",
                font=("Segoe UI", 11),
                cursor="hand2",
                command=lambda f=filename: self.launch(f)
            ).pack(fill="x", padx=12, pady=5)

        tk.Button(
            sidebar,
            text="Exit Enterprise",
            bg=PURPLE,
            fg=WHITE,
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            command=self.root.destroy
        ).pack(side="bottom", fill="x", padx=15, pady=20)

        main = tk.Frame(self.root, bg=BG)
        main.pack(
            side="left", fill="both",
            expand=True, padx=25, pady=20
        )

        tk.Label(
            main,
            text="Enterprise Security Command Center",
            font=("Segoe UI", 25, "bold"),
            fg=DARK, bg=BG
        ).pack(anchor="w")

        self.clock = tk.Label(
            main, bg=BG, fg=GRAY,
            font=("Segoe UI", 11)
        )
        self.clock.pack(anchor="w", pady=(0, 15))

        banner = tk.Frame(main, bg=PURPLE)
        banner.pack(fill="x", pady=(0, 15))

        tk.Label(
            banner,
            text="AEGIS ENTERPRISE v2.0",
            font=("Segoe UI", 25, "bold"),
            bg=PURPLE, fg=WHITE
        ).pack(anchor="w", padx=25, pady=(18, 5))

        tk.Label(
            banner,
            text="Monitor. Investigate. Defend. Comply. Report.",
            font=("Segoe UI", 13),
            bg=PURPLE, fg=WHITE
        ).pack(anchor="w", padx=25, pady=(0, 20))

        stats = tk.Frame(main, bg=BG)
        stats.pack(fill="x", pady=(0, 15))

        self.available_label = self.stat(
            stats, "Available Modules", "0"
        )

        self.running_label = self.stat(
            stats, "Running Modules", "0"
        )

        self.stat(stats, "Platform Version", "2.0")
        self.stat(stats, "Workspace", "Local")

        tk.Label(
            main,
            text="Security Applications",
            font=("Segoe UI", 18, "bold"),
            bg=BG, fg=DARK
        ).pack(anchor="w", pady=(0, 8))

        container = tk.Frame(main, bg=BG)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            container, bg=BG, highlightthickness=0
        )

        scrollbar = tk.Scrollbar(
            container, orient="vertical",
            command=canvas.yview
        )

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        canvas.configure(yscrollcommand=scrollbar.set)

        cards = tk.Frame(canvas, bg=BG)

        window_id = canvas.create_window(
            (0, 0), window=cards, anchor="nw"
        )

        cards.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfigure(
                window_id, width=e.width
            )
        )

        self.status_labels = {}

        for column in range(3):
            cards.columnconfigure(column, weight=1)

        for row in range((len(MODULES) + 2) // 3):
            cards.rowconfigure(row, weight=1)

        for index, item in enumerate(MODULES):
            name, filename, description = item

            card = tk.Frame(cards, bg=WHITE)
            card.grid(
                row=index // 3,
                column=index % 3,
                sticky="nsew",
                padx=5, pady=5
            )

            tk.Label(
                card,
                text=name,
                font=("Segoe UI", 12, "bold"),
                bg=WHITE, fg=DARK
            ).pack(anchor="w", padx=12, pady=(10, 2))

            tk.Label(
                card,
                text=description,
                wraplength=260,
                justify="left",
                font=("Segoe UI", 9),
                bg=WHITE, fg=GRAY
            ).pack(anchor="w", padx=12)

            status = tk.Label(
                card,
                text="Checking",
                font=("Segoe UI", 9, "bold"),
                bg=WHITE, fg=PURPLE
            )
            status.pack(anchor="w", padx=12, pady=3)

            self.status_labels[filename] = status

            tk.Button(
                card,
                text="Open Module",
                bg=PURPLE,
                fg=WHITE,
                relief="flat",
                cursor="hand2",
                command=lambda f=filename: self.launch(f)
            ).pack(anchor="w", padx=12, pady=(0, 10))

        tk.Label(
            main,
            text="Enterprise Activity Log",
            font=("Segoe UI", 15, "bold"),
            bg=BG, fg=DARK
        ).pack(anchor="w", pady=(10, 5))

        self.activity = tk.Text(
            main,
            height=4,
            bg=DARK,
            fg=WHITE,
            relief="flat",
            font=("Consolas", 10)
        )
        self.activity.pack(fill="x")

        self.log("AEGIS Enterprise initialized.")
        self.log("Security applications registered.")

    def stat(self, parent, title, value):
        frame = tk.Frame(parent, bg=WHITE)
        frame.pack(
            side="left", fill="both",
            expand=True, padx=4
        )

        tk.Label(
            frame,
            text=title,
            font=("Segoe UI", 10),
            bg=WHITE, fg=GRAY
        ).pack(pady=(10, 2))

        label = tk.Label(
            frame,
            text=value,
            font=("Segoe UI", 21, "bold"),
            bg=WHITE, fg=PURPLE
        )
        label.pack(pady=(0, 10))

        return label


if __name__ == "__main__":
    root = tk.Tk()
    app = AegisEnterprise(root)
    root.mainloop()