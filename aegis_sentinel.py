import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
import psutil
import time
import sys
import subprocess
import threading
from pathlib import Path
from datetime import datetime
from collections import deque
from monitor import MonitorEngine

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#0B111D"
PANEL = "#111D2D"
CYAN = "#22D3EE"
GREEN = "#34D399"
YELLOW = "#FBBF24"
RED = "#FB7185"
PURPLE = "#A78BFA"
MUTED = "#94A3B8"


class AegisSentinel(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AEGIS | Sentinel Edition v0.6")
        self.geometry("1400x850")
        self.minsize(1000, 700)
        self.configure(fg_color=BG)

        self.engine = MonitorEngine()
        self.running = True
        self.history = deque(maxlen=60)
        self.events = deque(maxlen=100)
        self.alert_states = {}
        self.last_net = psutil.net_io_counters()
        self.last_time = time.monotonic()

        psutil.cpu_percent()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_sidebar()
        self.build_dashboard()

        self.log_event("Sentinel monitoring initialized.")
        self.update_dashboard()

    def build_sidebar(self):

        sidebar = ctk.CTkFrame(
            self, width=230,
            corner_radius=0,
            fg_color=PANEL
        )

        sidebar.grid(
            row=0, column=0,
            sticky="nsew"
        )

        sidebar.grid_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="A E G I S",
            font=("Segoe UI", 34, "bold"),
            text_color=CYAN
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            sidebar,
            text="SENTINEL EDITION",
            text_color=MUTED
        ).pack(pady=(0, 40))

        actions = [
            ("Live Dashboard", self.show_dashboard),
            ("Process Inspector", self.inspect_processes),
            ("Network Intelligence", self.network_report),
            ("Security Assessment", self.security_assessment),
            ("Quick Malware Scan", self.quick_scan),
            ("Unified Workspace", self.open_unified),
            ("Pause / Resume", self.toggle_monitoring),
            ("Export Report", self.export_report)
        ]

        for name, command in actions:
            ctk.CTkButton(
                sidebar,
                text=name,
                command=command,
                height=45,
                anchor="w",
                fg_color="transparent",
                hover_color="#17394D"
            ).pack(fill="x", padx=12, pady=5)

        ctk.CTkLabel(
            sidebar,
            text="PROFESSIONAL EDITION\nVERSION 0.6",
            text_color=MUTED
        ).pack(side="bottom", pady=25)

    def build_dashboard(self):

        self.main = ctk.CTkScrollableFrame(
            self, fg_color=BG
        )

        self.main.grid(
            row=0, column=1,
            sticky="nsew",
            padx=15, pady=15
        )

        ctk.CTkLabel(
            self.main,
            text="Sentinel Command Center",
            font=("Segoe UI", 32, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))

        self.status = ctk.CTkLabel(
            self.main,
            text="LIVE MONITORING ACTIVE",
            text_color=GREEN,
            font=("Segoe UI", 16, "bold")
        )

        self.status.pack(anchor="w", padx=15, pady=10)

        cards = ctk.CTkFrame(
            self.main, fg_color="transparent"
        )

        cards.pack(fill="x", pady=15)

        self.cpu = self.metric(cards, "CPU", CYAN)
        self.memory = self.metric(cards, "Memory", PURPLE)
        self.disk = self.metric(cards, "Disk", YELLOW)
        self.processes = self.metric(cards, "Processes", GREEN)

        ctk.CTkLabel(
            self.main,
            text="Live Network Traffic",
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", padx=15, pady=10)

        self.traffic_label = ctk.CTkLabel(
            self.main,
            text="Collecting network data...",
            text_color=CYAN
        )

        self.traffic_label.pack(anchor="w", padx=15)

        self.chart = tk.Canvas(
            self.main,
            height=220,
            bg=PANEL,
            highlightthickness=0
        )

        self.chart.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(
            self.main,
            text="Security Event Timeline",
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", padx=15, pady=10)

        self.timeline = ctk.CTkTextbox(
            self.main,
            height=180,
            fg_color=PANEL,
            font=("Consolas", 13)
        )

        self.timeline.pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            self.main,
            text="Intelligence Report",
            font=("Segoe UI", 23, "bold"),
            text_color=PURPLE
        ).pack(anchor="w", padx=15, pady=10)

        self.report = ctk.CTkTextbox(
            self.main,
            height=300,
            fg_color=PANEL,
            font=("Consolas", 13)
        )

        self.report.pack(fill="x", padx=15, pady=10)
        self.report.insert("end", "AEGIS Sentinel ready.")

    def metric(self, parent, name, color):

        frame = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=15
        )

        frame.pack(
            side="left", fill="both",
            expand=True, padx=5
        )

        ctk.CTkLabel(
            frame,
            text=name,
            text_color=MUTED
        ).pack(pady=(20, 5))

        value = ctk.CTkLabel(
            frame,
            text="--",
            text_color=color,
            font=("Segoe UI", 30, "bold")
        )

        value.pack(pady=(0, 20))

        return value

    def log_event(self, message):

        stamp = datetime.now().strftime("%H:%M:%S")
        self.events.append(f"[{stamp}] {message}")

        self.timeline.delete("1.0", "end")
        self.timeline.insert(
            "end", "\n".join(reversed(self.events))
        )

    def check_alert(self, name, value, threshold):

        active = value >= threshold
        previous = self.alert_states.get(name, False)

        if active and not previous:
            self.log_event(
                f"WARNING: {name} usage is {value:.1f}%"
            )

        elif previous and not active:
            self.log_event(
                f"RECOVERY: {name} below threshold."
            )

        self.alert_states[name] = active

    def update_dashboard(self):

        if self.running:

            cpu = psutil.cpu_percent()
            memory = psutil.virtual_memory().percent
            disk = psutil.disk_usage(
                str(Path.home().anchor)
            ).percent

            self.cpu.configure(text=f"{cpu:.1f}%")
            self.memory.configure(text=f"{memory:.1f}%")
            self.disk.configure(text=f"{disk:.1f}%")
            self.processes.configure(
                text=str(len(psutil.pids()))
            )

            current = psutil.net_io_counters()
            now = time.monotonic()
            elapsed = max(now - self.last_time, 0.001)

            upload = max(
                0, current.bytes_sent -
                self.last_net.bytes_sent
            ) / elapsed / 1024

            download = max(
                0, current.bytes_recv -
                self.last_net.bytes_recv
            ) / elapsed / 1024

            self.last_net = current
            self.last_time = now

            self.history.append((upload, download))

            self.traffic_label.configure(
                text=(
                    f"Upload: {upload:.1f} KB/s"
                    f"     Download: {download:.1f} KB/s"
                )
            )

            self.draw_chart()

            self.check_alert("CPU", cpu, 90)
            self.check_alert("Memory", memory, 90)
            self.check_alert("Disk", disk, 90)

        self.after(2000, self.update_dashboard)

    def draw_chart(self):

        self.chart.delete("all")

        width = max(self.chart.winfo_width(), 100)
        height = 220

        for y in range(20, height, 40):
            self.chart.create_line(
                0, y, width, y,
                fill="#26364A",
                dash=(3, 4)
            )

        if len(self.history) < 2:
            return

        peak = max(
            1, max(max(pair) for pair in self.history)
        )

        for index, color in [(0, CYAN), (1, GREEN)]:

            points = []

            for i, pair in enumerate(self.history):

                x = 10 + i * (width - 20) / 59
                y = height - 15 - (
                    pair[index] / peak
                ) * (height - 35)

                points.extend([x, y])

            self.chart.create_line(
                *points, fill=color, width=2
            )

        self.chart.create_text(
            12, 12,
            anchor="nw",
            text=f"Peak: {peak:.1f} KB/s",
            fill=MUTED
        )

    def show_dashboard(self):
        self.main._parent_canvas.yview_moveto(0)

    def display_report(self, text):

        self.report.delete("1.0", "end")
        self.report.insert("end", str(text))
        self.main._parent_canvas.yview_moveto(1)

    def background_task(self, title, function):

        self.log_event(f"{title} started.")

        def worker():

            try:
                result = function()
                message = f"{title} completed."

            except Exception as error:
                result = f"Operation failed: {error}"
                message = f"{title} failed."

            self.after(
                0, lambda: self.finish_task(
                    message, result
                )
            )

        threading.Thread(
            target=worker, daemon=True
        ).start()

    def finish_task(self, message, result):

        self.log_event(message)
        self.display_report(result)

    def inspect_processes(self):

        def collect():

            rows = []

            for process in psutil.process_iter(
                ["pid", "name", "memory_percent"]
            ):

                try:
                    info = process.info
                    rows.append((
                        info["memory_percent"] or 0,
                        info["pid"],
                        info["name"]
                    ))

                except (
                    psutil.NoSuchProcess,
                    psutil.AccessDenied
                ):
                    continue

            rows.sort(reverse=True)

            lines = ["AEGIS PROCESS INSPECTOR", ""]

            for memory, pid, name in rows[:100]:
                lines.append(
                    f"PID {pid:<7} "
                    f"{memory:6.2f}%  {name}"
                )

            return "\n".join(lines)

        self.background_task(
            "Process inspection", collect
        )

    def network_report(self):

        self.background_task(
            "Monitoring report",
            self.engine.report
        )

    def security_assessment(self):

        def assess():
            from defense import DefenseEngine
            return DefenseEngine().report()

        self.background_task(
            "Security assessment", assess
        )

    def quick_scan(self):

        def scan():

            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    "Start-MpScan -ScanType QuickScan "
                    "-ErrorAction Stop"
                ],
                capture_output=True,
                text=True,
                timeout=3600,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            if result.returncode != 0:
                raise RuntimeError(
                    result.stderr.strip() or
                    "Defender scan unavailable."
                )

            return (
                "Microsoft Defender scan command "
                "returned successfully.\n"
                "Review Windows Security for scan "
                "status and threat results."
            )

        self.background_task(
            "Defender quick scan", scan
        )

    def open_unified(self):

        path = Path(__file__).with_name(
            "aegis_unified.py"
        )

        try:
            subprocess.Popen(
                [sys.executable, str(path)],
                cwd=str(path.parent)
            )

            self.log_event(
                "Unified workspace launched."
            )

        except OSError as error:
            self.log_event(str(error))

    def toggle_monitoring(self):

        self.running = not self.running

        if self.running:

            self.last_net = psutil.net_io_counters()
            self.last_time = time.monotonic()

            self.status.configure(
                text="LIVE MONITORING ACTIVE",
                text_color=GREEN
            )

            self.log_event("Monitoring resumed.")

        else:

            self.status.configure(
                text="MONITORING PAUSED",
                text_color=YELLOW
            )

            self.log_event("Monitoring paused.")

    def export_report(self):

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile="AEGIS_Sentinel_Report.txt",
            filetypes=[("Text report", "*.txt")]
        )

        if not path:
            return

        try:

            content = (
                "AEGIS SENTINEL SECURITY REPORT\n"
                + datetime.now().isoformat()
                + "\n\n"
                + self.report.get("1.0", "end")
                + "\nEVENT TIMELINE\n"
                + "\n".join(self.events)
            )

            Path(path).write_text(
                content, encoding="utf-8"
            )

            self.log_event("Report exported.")

        except OSError as error:
            self.log_event(f"Export failed: {error}")


if __name__ == "__main__":
    app = AegisSentinel()
    app.mainloop()