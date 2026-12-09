import customtkinter as ctk
import threading
import queue
import subprocess
import sys
from pathlib import Path
from datetime import datetime
from tkinter import filedialog, messagebox
from guardian import GuardianEngine

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

BG = "#F5F6FA"
WHITE = "#FFFFFF"
PURPLE = "#5940D5"
DARK_PURPLE = "#35238C"
LIGHT_PURPLE = "#EEEAFB"
TEXT = "#202438"
MUTED = "#697386"
GREEN = "#16856B"
BORDER = "#E2E5ED"


class AegisGuardian(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AEGIS | Guardian v0.7")
        self.geometry("1400x900")
        self.minsize(1000, 700)
        self.configure(fg_color=BG)

        self.results = queue.Queue()
        self.report_text = ""
        self.busy = False
        self.monitoring = False
        self.monitor_job = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_sidebar()
        self.build_dashboard()

        self.after(200, self.check_results)

    def build_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=240,
            corner_radius=0,
            fg_color=WHITE
        )

        sidebar.grid(
            row=0, column=0, sticky="ns"
        )

        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="AEGIS",
            font=("Segoe UI", 32, "bold"),
            text_color=PURPLE
        ).pack(pady=(30, 0))

        ctk.CTkLabel(
            sidebar,
            text="SECURITY WORKSPACE",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(pady=(0, 35))

        items = [
            ("Guardian Overview", self.refresh),
            ("Security Assessment", self.refresh),
            ("Start Monitoring", self.start_monitoring),
            ("Stop Monitoring", self.stop_monitoring),
            ("Live SOC", lambda: self.launch(
                "aegis_sentinel.py")),
            ("AI Analyst", lambda: self.launch(
                "aegis_intelligence.py")),
            ("Unified Workspace", lambda: self.launch(
                "aegis_unified.py")),
            ("Windows Security", self.windows_security),
            ("Export Report", self.export_report)
        ]

        for name, command in items:

            ctk.CTkButton(
                sidebar,
                text=name,
                command=command,
                anchor="w",
                height=44,
                corner_radius=8,
                fg_color="transparent",
                hover_color=LIGHT_PURPLE,
                text_color=TEXT,
                font=("Segoe UI", 14)
            ).pack(fill="x", padx=12, pady=4)

        ctk.CTkLabel(
            sidebar,
            text="GUARDIAN EDITION\nVERSION 0.7",
            text_color=MUTED,
            font=("Segoe UI", 12)
        ).pack(side="bottom", pady=25)

    def build_dashboard(self):

        main = ctk.CTkScrollableFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )

        main.grid(
            row=0, column=1,
            sticky="nsew", padx=20, pady=20
        )

        main.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            main,
            text="Guardian Security Center",
            font=("Segoe UI", 32, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=10, pady=(5, 0))

        ctk.CTkLabel(
            main,
            text="Monitor security controls and investigate endpoint events.",
            font=("Segoe UI", 15),
            text_color=MUTED
        ).pack(anchor="w", padx=10, pady=(0, 20))

        banner = ctk.CTkFrame(
            main,
            fg_color=PURPLE,
            corner_radius=18
        )

        banner.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(
            banner,
            text="AEGIS GUARDIAN",
            font=("Segoe UI", 28, "bold"),
            text_color=WHITE
        ).pack(anchor="w", padx=28, pady=(25, 5))

        ctk.CTkLabel(
            banner,
            text="Intelligent defense. Human-centered security.",
            font=("Segoe UI", 16),
            text_color=WHITE
        ).pack(anchor="w", padx=28)

        self.scan_button = ctk.CTkButton(
            banner,
            text="Run Guardian Assessment",
            command=self.refresh,
            fg_color=WHITE,
            hover_color=LIGHT_PURPLE,
            text_color=PURPLE,
            height=42,
            font=("Segoe UI", 14, "bold")
        )

        self.scan_button.pack(
            anchor="w", padx=28, pady=25
        )

        cards = ctk.CTkFrame(
            main, fg_color="transparent"
        )

        cards.pack(fill="x", padx=10, pady=15)

        for i in range(3):
            cards.grid_columnconfigure(i, weight=1)

        self.engine_label = self.make_card(
            cards, 0, "Guardian Engine", "Ready"
        )

        self.monitor_label = self.make_card(
            cards, 1, "Monitoring", "Standby"
        )

        self.status_label = self.make_card(
            cards, 2, "Assessment", "Not checked"
        )

        panel = ctk.CTkFrame(
            main,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        panel.pack(fill="both", padx=10, pady=10)

        ctk.CTkLabel(
            panel,
            text="Security Intelligence Report",
            font=("Segoe UI", 23, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=20)

        self.output = ctk.CTkTextbox(
            panel,
            height=360,
            fg_color=BG,
            text_color=TEXT,
            font=("Consolas", 13),
            corner_radius=10,
            wrap="word"
        )

        self.output.pack(
            fill="both", expand=True,
            padx=20, pady=(0, 15)
        )

        self.show_text(
            "Guardian workspace ready.\n\n"
            "Run an assessment to inspect security events.\n\n"
            "Guardian does not replace antivirus protection."
        )

        self.progress = ctk.CTkProgressBar(
            panel,
            progress_color=PURPLE,
            mode="indeterminate"
        )

        self.progress.pack(
            fill="x", padx=20, pady=15
        )

        self.progress.set(0)

        ctk.CTkButton(
            panel,
            text="Export Security Report",
            command=self.export_report,
            fg_color=PURPLE,
            hover_color=DARK_PURPLE,
            height=42
        ).pack(fill="x", padx=20, pady=(0, 20))

        ctk.CTkLabel(
            main,
            text="Security findings require human verification.",
            text_color=MUTED
        ).pack(pady=15)

    def make_card(self, parent, column, title, value):

        card = ctk.CTkFrame(
            parent,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        card.grid(
            row=0, column=column,
            sticky="nsew", padx=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color=MUTED,
            font=("Segoe UI", 14)
        ).pack(anchor="w", padx=20, pady=(20, 5))

        label = ctk.CTkLabel(
            card,
            text=value,
            text_color=PURPLE,
            font=("Segoe UI", 25, "bold")
        )

        label.pack(anchor="w", padx=20, pady=(0, 20))

        return label

    def show_text(self, text):

        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def refresh(self):

        if self.busy:
            return

        self.busy = True

        self.scan_button.configure(state="disabled")
        self.status_label.configure(text="Checking")
        self.progress.start()

        threading.Thread(
            target=self.run_assessment,
            daemon=True
        ).start()

    def run_assessment(self):

        try:

            engine = GuardianEngine()
            report = engine.report()

            self.results.put(("success", str(report)))

        except Exception as error:

            self.results.put(("error", str(error)))

    def check_results(self):

        try:

            while True:

                status, result = self.results.get_nowait()

                self.busy = False
                self.progress.stop()
                self.progress.set(0)

                self.scan_button.configure(state="normal")

                if status == "success":

                    self.report_text = (
                        "AEGIS GUARDIAN SECURITY REPORT\n"
                        "================================\n\n"
                        f"Generated: {datetime.now()}\n\n"
                        + result
                    )

                    self.show_text(self.report_text)

                    self.engine_label.configure(
                        text="Responding",
                        text_color=GREEN
                    )

                    self.status_label.configure(
                        text="Completed",
                        text_color=GREEN
                    )

                else:

                    self.status_label.configure(
                        text="Unavailable",
                        text_color="#C0392B"
                    )

                    self.engine_label.configure(
                        text="Check error",
                        text_color="#C0392B"
                    )

                    self.show_text(
                        "Assessment failed:\n\n" + result
                    )

        except queue.Empty:
            pass

        self.after(200, self.check_results)

    def start_monitoring(self):

        if self.monitoring:
            return

        self.monitoring = True

        self.monitor_label.configure(
            text="Active",
            text_color=GREEN
        )

        self.monitor_cycle()

    def monitor_cycle(self):

        self.monitor_job = None

        if self.monitoring:

            self.refresh()

            self.monitor_job = self.after(
                30000, self.monitor_cycle
            )

    def stop_monitoring(self):

        self.monitoring = False

        if self.monitor_job is not None:
            self.after_cancel(self.monitor_job)
            self.monitor_job = None

        self.monitor_label.configure(
            text="Standby",
            text_color=PURPLE
        )

    def launch(self, filename):

        path = Path(__file__).resolve().parent / filename

        if not path.exists():

            messagebox.showerror(
                "AEGIS",
                f"Module not found: {filename}"
            )

            return

        try:

            subprocess.Popen(
                [sys.executable, str(path)],
                cwd=str(path.parent)
            )

        except Exception as error:

            messagebox.showerror(
                "Launch error", str(error)
            )

    def windows_security(self):

        try:

            import os
            os.startfile("windowsdefender:")

        except Exception as error:

            messagebox.showerror(
                "Windows Security", str(error)
            )

    def export_report(self):

        if not self.report_text:

            messagebox.showinfo(
                "AEGIS",
                "Run an assessment before exporting."
            )

            return

        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile="AEGIS_Guardian_Report.txt",
            filetypes=[("Text Report", "*.txt")]
        )

        if filename:

            try:

                Path(filename).write_text(
                    self.report_text,
                    encoding="utf-8"
                )

                messagebox.showinfo(
                    "AEGIS",
                    "Security report exported."
                )

            except Exception as error:

                messagebox.showerror(
                    "Export error", str(error)
                )


if __name__ == "__main__":

    app = AegisGuardian()
    app.mainloop()