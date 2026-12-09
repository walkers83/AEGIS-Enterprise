
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
import threading
import queue
import os
from pathlib import Path
from report_studio import ReportStudio


PURPLE = "#4935CC"
BACKGROUND = "#F3F4F8"
WHITE = "#FFFFFF"
DARK = "#172033"


class AegisReports:

    def __init__(self, root):
        self.root = root
        self.studio = ReportStudio()
        self.results = queue.Queue()
        self.busy = False

        root.title("AEGIS | AI Report Studio v1.2")
        root.geometry("1350x850")
        root.minsize(950, 700)
        root.configure(bg=BACKGROUND)

        self.company = tk.StringVar()
        self.report_type = tk.StringVar(
            value="Cybersecurity Assessment"
        )
        self.status = tk.StringVar(value="Report Studio Ready")

        self.build()
        self.root.after(150, self.check_results)

    def build(self):
        sidebar = tk.Frame(
            self.root, bg=WHITE, width=245
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="AEGIS",
            font=("Segoe UI", 32, "bold"),
            fg=PURPLE,
            bg=WHITE
        ).pack(pady=(30, 0))

        tk.Label(
            sidebar,
            text="SECURITY WORKSPACE",
            fg="#64748B",
            bg=WHITE
        ).pack(pady=(0, 30))

        actions = [
            ("Generate Report", self.generate),
            ("AI-Assisted Report", self.generate_ai),
            ("Import Findings", self.import_findings),
            ("Export Text", lambda: self.export("text")),
            ("Export Word", lambda: self.export("word")),
            ("Export PDF", lambda: self.export("pdf")),
            ("Export PowerPoint",
             lambda: self.export("powerpoint")),
            ("Check AI Models", self.check_ai),
            ("Open Report Folder", self.open_folder),
            ("Clear Workspace", self.clear),
        ]

        for label, command in actions:
            tk.Button(
                sidebar,
                text=label,
                command=command,
                bg=WHITE,
                fg=DARK,
                relief="flat",
                anchor="w",
                padx=20,
                pady=11,
                font=("Segoe UI", 11)
            ).pack(fill="x")

        main = tk.Frame(self.root, bg=BACKGROUND)
        main.pack(
            side="left", fill="both",
            expand=True, padx=25, pady=20
        )

        tk.Label(
            main,
            text="AI Report Studio",
            font=("Segoe UI", 28, "bold"),
            bg=BACKGROUND,
            fg=DARK
        ).pack(anchor="w")

        tk.Label(
            main,
            text="Analyze. Document. Present. Protect.",
            font=("Segoe UI", 12),
            bg=BACKGROUND,
            fg="#64748B"
        ).pack(anchor="w", pady=(0, 15))

        banner = tk.Frame(main, bg=PURPLE)
        banner.pack(fill="x", pady=(0, 15))

        tk.Label(
            banner,
            text="AEGIS INTELLIGENT REPORTING",
            font=("Segoe UI", 23, "bold"),
            bg=PURPLE,
            fg=WHITE
        ).pack(anchor="w", padx=20, pady=(18, 5))

        tk.Label(
            banner,
            text="Security intelligence and professional business reporting",
            font=("Segoe UI", 12),
            bg=PURPLE,
            fg=WHITE
        ).pack(anchor="w", padx=20, pady=(0, 18))

        controls = tk.Frame(main, bg=WHITE)
        controls.pack(fill="x", pady=(0, 10))

        tk.Label(
            controls,
            text="Company / Organization",
            bg=WHITE,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 3))

        ttk.Entry(
            controls,
            textvariable=self.company,
            font=("Segoe UI", 12)
        ).pack(fill="x", padx=15, pady=(0, 8))

        tk.Label(
            controls,
            text="Report Type",
            bg=WHITE,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", padx=15)

        ttk.Combobox(
            controls,
            textvariable=self.report_type,
            state="readonly",
            values=[
                "Cybersecurity Assessment",
                "Executive Security Report",
                "Digital Forensics Investigation",
                "Incident Response Report",
                "Threat Intelligence Report",
                "Business Compliance Report",
                "Risk Assessment",
                "Security Policy Report",
                "Network Security Report",
                "Business Continuity Report"
            ]
        ).pack(fill="x", padx=15, pady=(5, 12))

        tk.Label(
            main,
            text="Security Findings / Investigation Notes",
            font=("Segoe UI", 12, "bold"),
            bg=BACKGROUND,
            fg=DARK
        ).pack(anchor="w")

        self.findings = ScrolledText(
            main,
            height=6,
            font=("Consolas", 11),
            wrap="word"
        )
        self.findings.pack(fill="x", pady=(5, 10))

        buttons = tk.Frame(main, bg=BACKGROUND)
        buttons.pack(fill="x", pady=(0, 10))

        for label, command in [
            ("Generate Report", self.generate),
            ("Generate with AI", self.generate_ai)
        ]:
            tk.Button(
                buttons,
                text=label,
                command=command,
                bg=PURPLE,
                fg=WHITE,
                relief="flat",
                padx=20,
                pady=9,
                font=("Segoe UI", 11, "bold")
            ).pack(side="left", padx=(0, 10))

        tk.Label(
            main,
            text="Editable Report Preview",
            font=("Segoe UI", 15, "bold"),
            bg=BACKGROUND,
            fg=DARK
        ).pack(anchor="w")

        self.preview = ScrolledText(
            main,
            font=("Consolas", 11),
            wrap="word"
        )
        self.preview.pack(
            fill="both", expand=True, pady=(5, 10)
        )

        tk.Label(
            main,
            textvariable=self.status,
            bg=BACKGROUND,
            fg=PURPLE,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

    def inputs(self):
        company = self.company.get().strip()
        report_type = self.report_type.get()
        findings = self.findings.get(
            "1.0", "end-1c"
        ).strip()

        if not company or not findings:
            messagebox.showwarning(
                "Missing Information",
                "Enter a company name and security findings."
            )
            return None

        return company, report_type, findings

    def show_report(self, report):
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", str(report))

    def generate(self):
        if self.busy:
            return

        data = self.inputs()
        if not data:
            return

        try:
            report = self.studio.generate_report(*data)
            self.show_report(report)
            self.status.set("Report generated successfully")
        except Exception as error:
            messagebox.showerror("Report Error", str(error))

    def generate_ai(self):
        if self.busy:
            return

        data = self.inputs()
        if not data:
            return

        self.busy = True
        self.status.set("Local AI is generating your report...")

        def worker():
            try:
                report = self.studio.ai_report(*data)
                self.results.put(("report", report))
            except Exception as error:
                self.results.put(("error", str(error)))

        threading.Thread(
            target=worker, daemon=True
        ).start()

    def check_results(self):
        try:
            kind, result = self.results.get_nowait()
            self.busy = False

            if kind == "report":
                self.show_report(result)
                self.status.set(
                    "AI report ready - human review required"
                )
            elif kind == "models":
                self.status.set("AI model check completed")
                messagebox.showinfo("Local AI Models", result)
            else:
                self.status.set("Operation failed")
                messagebox.showerror("AEGIS Error", result)

        except queue.Empty:
            pass

        self.root.after(150, self.check_results)

    def export(self, format_name):
        report = self.preview.get(
            "1.0", "end-1c"
        ).strip()

        if not report:
            messagebox.showwarning(
                "No Report",
                "Generate a report before exporting."
            )
            return

        try:
            exporter = getattr(
                self.studio, "export_" + format_name
            )
            path = exporter(report)
            self.status.set("Export completed")

            messagebox.showinfo(
                "Export Successful",
                f"Report exported:\n{path}"
            )
        except Exception as error:
            messagebox.showerror("Export Error", str(error))

    def import_findings(self):
        path = filedialog.askopenfilename(
            filetypes=[
                ("Text and log files", "*.txt *.log *.csv *.json"),
                ("All files", "*.*")
            ]
        )

        if path:
            try:
                content = Path(path).read_text(
                    encoding="utf-8", errors="replace"
                )
                self.findings.delete("1.0", "end")
                self.findings.insert("1.0", content)
                self.status.set("Findings imported")
            except Exception as error:
                messagebox.showerror(
                    "Import Error", str(error)
                )

    def check_ai(self):
        if self.busy:
            return

        self.busy = True
        self.status.set("Checking local AI models...")

        def worker():
            try:
                models = self.studio.available_models()
                result = "\n".join(map(str, models))
                self.results.put(
                    ("models", result or "No models found")
                )
            except Exception as error:
                self.results.put(("error", str(error)))

        threading.Thread(
            target=worker, daemon=True
        ).start()

    def open_folder(self):
        try:
            folder = Path(self.studio.data_dir)
            folder.mkdir(parents=True, exist_ok=True)
            os.startfile(str(folder))
        except Exception as error:
            messagebox.showerror("Folder Error", str(error))

    def clear(self):
        if self.busy:
            return

        if messagebox.askyesno(
            "Clear Workspace",
            "Clear the current report and findings?"
        ):
            self.company.set("")
            self.findings.delete("1.0", "end")
            self.preview.delete("1.0", "end")
            self.status.set("Workspace cleared")


if __name__ == "__main__":
    root = tk.Tk()
    app = AegisReports(root)
    root.mainloop()
