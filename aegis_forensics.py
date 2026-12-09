
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import json
import threading
import subprocess
import sys
from pathlib import Path

from forensics import ForensicsEngine


BG = "#F4F5FA"
WHITE = "#FFFFFF"
PURPLE = "#5038CE"
TEXT = "#192035"
MUTED = "#697386"
GREEN = "#078568"


class AegisForensics:

    def __init__(self, root):
        self.root = root
        self.engine = ForensicsEngine()
        self.case_id = None
        self.case_ids = []
        self.busy = False

        root.title("AEGIS | Digital Forensics v0.9")
        root.geometry("1400x850")
        root.minsize(950, 650)
        root.configure(bg=BG)

        if sys.platform == "win32":
            root.state("zoomed")

        self.build_interface()
        self.refresh_cases()

    def build_interface(self):
        sidebar = tk.Frame(
            self.root, bg=WHITE, width=230
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="AEGIS",
            font=("Segoe UI", 30, "bold"),
            fg=PURPLE,
            bg=WHITE
        ).pack(pady=(35, 0))

        tk.Label(
            sidebar,
            text="SECURITY WORKSPACE",
            font=("Segoe UI", 9),
            fg=MUTED,
            bg=WHITE
        ).pack(pady=(0, 35))

        actions = [
            ("Forensics Overview", self.show_overview),
            ("Create Investigation", self.create_case),
            ("Collect Evidence", self.collect_evidence),
            ("Verify Evidence", self.verify_evidence),
            ("Evidence History", self.show_evidence),
            ("Chain of Custody", self.show_custody),
            ("Investigation Timeline", self.show_timeline),
            ("Search Evidence", self.search_evidence),
            ("Global Threat Intelligence",
             lambda: self.launch("aegis_threats.py")),
            ("Live SOC",
             lambda: self.launch("aegis_sentinel.py")),
            ("Export Report", self.export_report)
        ]

        for title, command in actions:
            tk.Button(
                sidebar,
                text=title,
                command=command,
                bg=WHITE,
                fg=TEXT,
                activebackground="#EDE9FF",
                relief="flat",
                anchor="w",
                padx=18,
                pady=12,
                font=("Segoe UI", 11),
                cursor="hand2"
            ).pack(fill="x")

        tk.Label(
            sidebar,
            text="FORENSICS EDITION\nVERSION 0.9",
            fg=MUTED,
            bg=WHITE,
            font=("Segoe UI", 10)
        ).pack(side="bottom", pady=20)

        main = tk.Frame(self.root, bg=BG)
        main.pack(
            side="left", fill="both",
            expand=True, padx=25, pady=20
        )

        tk.Label(
            main,
            text="Digital Forensics Investigation Center",
            font=("Segoe UI", 25, "bold"),
            fg=TEXT,
            bg=BG
        ).pack(anchor="w")

        tk.Label(
            main,
            text="Preserve evidence. Verify integrity. Investigate incidents.",
            font=("Segoe UI", 12),
            fg=MUTED,
            bg=BG
        ).pack(anchor="w", pady=(5, 20))

        banner = tk.Frame(main, bg=PURPLE)
        banner.pack(fill="x")

        tk.Label(
            banner,
            text="AEGIS DIGITAL FORENSICS",
            font=("Segoe UI", 24, "bold"),
            fg=WHITE,
            bg=PURPLE
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            banner,
            text="Evidence management and incident investigation.",
            font=("Segoe UI", 12),
            fg=WHITE,
            bg=PURPLE
        ).pack(anchor="w", padx=25)

        tk.Button(
            banner,
            text="Create New Investigation",
            command=self.create_case,
            bg=WHITE,
            fg=PURPLE,
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=10
        ).pack(anchor="w", padx=25, pady=20)

        cards = tk.Frame(main, bg=BG)
        cards.pack(fill="x", pady=15)

        self.case_count = self.card(
            cards, "Investigation Cases", "0"
        )
        self.evidence_count = self.card(
            cards, "Case Evidence", "0"
        )
        self.custody_count = self.card(
            cards, "Custody Records", "0"
        )

        selector = tk.Frame(main, bg=WHITE)
        selector.pack(fill="x", pady=(0, 10))

        tk.Label(
            selector,
            text="Active Investigation",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=10, pady=12)

        self.case_selector = ttk.Combobox(
            selector,
            state="readonly",
            font=("Segoe UI", 11)
        )
        self.case_selector.pack(
            side="left", fill="x",
            expand=True, padx=10
        )

        self.case_selector.bind(
            "<<ComboboxSelected>>",
            self.select_case
        )

        tk.Button(
            selector,
            text="Refresh",
            command=self.refresh_cases,
            bg=PURPLE,
            fg=WHITE,
            relief="flat",
            padx=15
        ).pack(side="right", padx=10)

        report_frame = tk.Frame(main, bg=WHITE)
        report_frame.pack(fill="both", expand=True)

        tk.Label(
            report_frame,
            text="Investigation Report",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w", padx=15, pady=12)

        text_frame = tk.Frame(report_frame, bg=WHITE)
        text_frame.pack(
            fill="both", expand=True,
            padx=15, pady=(0, 15)
        )

        scroll = ttk.Scrollbar(text_frame)
        scroll.pack(side="right", fill="y")

        self.output = tk.Text(
            text_frame,
            bg=BG,
            fg=TEXT,
            font=("Consolas", 11),
            relief="flat",
            wrap="word",
            yscrollcommand=scroll.set,
            padx=12,
            pady=12
        )
        self.output.pack(fill="both", expand=True)
        scroll.config(command=self.output.yview)

        self.status = tk.StringVar(
            value="Forensics workspace ready."
        )

        tk.Label(
            main,
            textvariable=self.status,
            fg=GREEN,
            bg=BG,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=8)

    def card(self, parent, title, value):
        frame = tk.Frame(parent, bg=WHITE)
        frame.pack(
            side="left", fill="both",
            expand=True, padx=5
        )

        tk.Label(
            frame,
            text=title,
            fg=MUTED,
            bg=WHITE,
            font=("Segoe UI", 11)
        ).pack(pady=(15, 5))

        variable = tk.StringVar(value=value)

        tk.Label(
            frame,
            textvariable=variable,
            fg=PURPLE,
            bg=WHITE,
            font=("Segoe UI", 25, "bold")
        ).pack(pady=(0, 15))

        return variable

    def display(self, content):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", content)
        self.output.configure(state="disabled")

    def refresh_cases(self):
        cases = self.engine.list_cases()
        self.case_count.set(str(len(cases)))

        self.case_ids = [
            case["case_id"] for case in cases
        ]

        self.case_selector["values"] = [
            f'{case["case_id"]} | {case["title"]}'
            for case in cases
        ]

        if self.case_ids:
            index = (
                self.case_ids.index(self.case_id)
                if self.case_id in self.case_ids
                else 0
            )
            self.case_selector.current(index)
            self.case_id = self.case_ids[index]
        else:
            self.case_id = None
            self.case_selector.set("")

        self.update_counts()
        self.show_overview()

    def update_counts(self):
        if self.case_id:
            evidence = self.engine.list_evidence(
                self.case_id
            )
            custody = self.engine.chain_of_custody(
                self.case_id
            )
            self.evidence_count.set(str(len(evidence)))
            self.custody_count.set(str(len(custody)))
        else:
            self.evidence_count.set("0")
            self.custody_count.set("0")

    def select_case(self, event=None):
        index = self.case_selector.current()

        if index >= 0:
            self.case_id = self.case_ids[index]
            self.update_counts()
            self.show_overview()

    def require_case(self):
        if not self.case_id:
            messagebox.showwarning(
                "Investigation Required",
                "Create or select an investigation first."
            )
            return False

        return True

    def show_overview(self):
        if self.case_id:
            self.display(
                self.engine.report(self.case_id)
            )
        else:
            self.display(
                "AEGIS DIGITAL FORENSICS\n"
                "=======================\n\n"
                "Forensics engine operational.\n\n"
                "Create an investigation to begin.\n\n"
                "Available capabilities:\n"
                "- Investigation case management\n"
                "- Authorized file collection\n"
                "- MD5, SHA-1 and SHA-256 hashing\n"
                "- Evidence integrity verification\n"
                "- Chain of custody records\n"
                "- Investigation timelines\n"
                "- JSON report export\n\n"
                "Use only authorized evidence.\n"
                "Professional validation is required."
            )

    def create_case(self):
        title = simpledialog.askstring(
            "New Investigation", "Case title:"
        )
        if not title or not title.strip():
            return

        investigator = simpledialog.askstring(
            "Investigator", "Investigator name:"
        )
        if not investigator or not investigator.strip():
            return

        description = simpledialog.askstring(
            "Case Description", "Investigation details:"
        )

        try:
            self.case_id = self.engine.create_case(
                title, investigator, description or ""
            )
            self.refresh_cases()
            self.status.set("Investigation created.")

        except Exception as error:
            messagebox.showerror("Error", str(error))

    def run_task(self, task, completed):
        if self.busy:
            messagebox.showinfo(
                "Please Wait",
                "An evidence operation is running."
            )
            return

        self.busy = True
        self.status.set("Processing evidence...")

        def finish(result, error):
            self.busy = False

            if error:
                self.status.set("Operation failed.")
                messagebox.showerror("Error", error)
            else:
                completed(result)

        def worker():
            try:
                result = task()
                self.root.after(
                    0, finish, result, None
                )
            except Exception as error:
                self.root.after(
                    0, finish, None, str(error)
                )

        threading.Thread(
            target=worker, daemon=True
        ).start()

    def collect_evidence(self):
        if not self.require_case():
            return

        path = filedialog.askopenfilename(
            title="Select Authorized Evidence"
        )

        if not path:
            return

        investigator = simpledialog.askstring(
            "Investigator", "Investigator name:"
        )

        if not investigator or not investigator.strip():
            return

        if not messagebox.askyesno(
            "Authorization",
            "Confirm you are authorized to collect this file."
        ):
            return

        case_id = self.case_id

        def completed(evidence_id):
            self.update_counts()
            self.show_evidence()
            self.status.set("Evidence collected and verified.")
            messagebox.showinfo(
                "Evidence Collected",
                f"Evidence ID:\n{evidence_id}"
            )

        self.run_task(
            lambda: self.engine.add_evidence(
                case_id, path, investigator
            ),
            completed
        )

    def show_evidence(self):
        if not self.require_case():
            return

        records = self.engine.list_evidence(
            self.case_id
        )

        self.display(
            "DIGITAL EVIDENCE INVENTORY\n\n"
            + json.dumps(records, indent=4)
        )

    def verify_evidence(self):
        if not self.require_case():
            return

        evidence = self.engine.list_evidence(
            self.case_id
        )

        if not evidence:
            messagebox.showinfo(
                "Evidence", "No evidence collected."
            )
            return

        self.show_evidence()

        evidence_id = simpledialog.askstring(
            "Verify Evidence",
            "Enter the evidence ID shown in the report:"
        )

        if not evidence_id:
            return

        evidence_id = evidence_id.strip().upper()

        if evidence_id not in [
            item["evidence_id"] for item in evidence
        ]:
            messagebox.showerror(
                "Error",
                "Evidence ID not found in this case."
            )
            return

        investigator = simpledialog.askstring(
            "Investigator", "Investigator name:"
        )

        if not investigator or not investigator.strip():
            return

        def completed(result):
            self.update_counts()
            self.display(
                "EVIDENCE INTEGRITY VERIFICATION\n\n"
                f"Evidence ID: {evidence_id}\n"
                f"Result: {result}\n\n"
                "Verification recorded in chain of custody."
            )
            self.status.set(result)

        self.run_task(
            lambda: self.engine.verify_evidence(
                evidence_id, investigator
            ),
            completed
        )

    def show_custody(self):
        if self.require_case():
            self.display(
                "CHAIN OF CUSTODY\n\n"
                + json.dumps(
                    self.engine.chain_of_custody(
                        self.case_id
                    ),
                    indent=4
                )
            )

    def show_timeline(self):
        if self.require_case():
            self.display(
                "INVESTIGATION TIMELINE\n\n"
                + json.dumps(
                    self.engine.timeline(self.case_id),
                    indent=4
                )
            )

    def search_evidence(self):
        if not self.require_case():
            return

        keyword = simpledialog.askstring(
            "Search Evidence",
            "Enter filename, hash or metadata keyword:"
        )

        if keyword and keyword.strip():
            results = self.engine.search_evidence(
                self.case_id, keyword.strip()
            )

            self.display(
                "EVIDENCE SEARCH RESULTS\n\n"
                + json.dumps(results, indent=4)
            )

    def export_report(self):
        if not self.require_case():
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            initialfile=f"{self.case_id}_report.json",
            filetypes=[("JSON Report", "*.json")]
        )

        if path:
            try:
                self.engine.export_report(
                    self.case_id, path
                )
                self.status.set("Report exported.")
                messagebox.showinfo(
                    "Report Exported", path
                )
            except Exception as error:
                messagebox.showerror(
                    "Export Error", str(error)
                )

    def launch(self, filename):
        path = Path(__file__).resolve().parent / filename

        if path.is_file():
            try:
                subprocess.Popen(
                    [sys.executable, str(path)],
                    cwd=str(path.parent)
                )
            except OSError as error:
                messagebox.showerror(
                    "Launch Error", str(error)
                )
        else:
            messagebox.showerror(
                "Module Missing", filename
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = AegisForensics(root)
    root.mainloop()
