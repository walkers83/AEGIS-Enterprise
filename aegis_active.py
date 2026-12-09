import customtkinter as ctk
import threading
import json
from tkinter import messagebox
from aegis_pro import AegisPro
from defense import DefenseEngine


class AegisActive(AegisPro):

    def __init__(self):
        self.engine = DefenseEngine()
        super().__init__()

        self.title("AEGIS | Active Defense v0.3")

    def defense(self):
        self.clear("Defense Center")

        self.heading(
            "Active Defense Center",
            "Endpoint protection and security intelligence."
        )

        cards = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        cards.pack(fill="x", pady=10)

        cards.grid_columnconfigure(0, weight=1)
        cards.grid_columnconfigure(1, weight=1)

        frame, self.firewall_label = self.card(
            cards,
            "Firewall Protection",
            "Not checked",
            "#22D3EE"
        )
        frame.grid(
            row=0, column=0,
            sticky="nsew", padx=5, pady=5
        )

        frame, self.antivirus_label = self.card(
            cards,
            "Real-Time Protection",
            "Not checked",
            "#FBBF24"
        )
        frame.grid(
            row=0, column=1,
            sticky="nsew", padx=5, pady=5
        )

        self.button(
            "Run Security Assessment",
            self.refresh_security
        )

        self.button(
            "Run Quick Malware Scan",
            lambda: self.confirm_action(
                "Quick Malware Scan",
                self.engine.quick_scan
            )
        )

        self.button(
            "Run Full System Scan",
            lambda: self.confirm_action(
                "Full System Scan",
                self.engine.full_scan
            )
        )

        self.button(
            "Update Threat Definitions",
            lambda: self.confirm_action(
                "Threat Definition Update",
                self.engine.update_definitions
            )
        )

        self.button(
            "Review Threat History",
            lambda: self.execute(
                "Threat History",
                self.engine.threat_history
            )
        )

        self.button(
            "Inspect Antivirus Providers",
            lambda: self.execute(
                "Antivirus Providers",
                self.engine.antivirus_providers
            )
        )

        self.button(
            "Open Windows Security",
            lambda: self.execute(
                "Windows Security",
                self.engine.open_windows_security
            )
        )

        self.textbox(
            "AEGIS ACTIVE DEFENSE\n\n"
            "Run an assessment to inspect your "
            "current security controls.\n\n"
            "Scan and update operations use "
            "Microsoft Defender."
        )

        self.button(
            "Export Defense Report",
            self.export
        )

    def assessment(self):
        self.defense()
        self.refresh_security()

    def refresh_security(self):
        self.execute(
            "Security Assessment",
            self.engine.assessment
        )

    def confirm_action(self, title, action):
        if self.busy:
            messagebox.showinfo(
                "AEGIS",
                "Another security operation is running."
            )
            return

        approved = messagebox.askyesno(
            "Confirm Security Operation",
            f"Start {title}?\n\n"
            "Microsoft Defender will perform this "
            "operation using its configured policies.\n\n"
            "Scans may consume system resources "
            "and remediate detected threats.\n\n"
            "Continue only if authorized."
        )

        if approved:
            self.execute(title, action)

    def execute(self, title, action):
        if self.busy:
            messagebox.showinfo(
                "AEGIS",
                "Please wait for the current "
                "security operation to finish."
            )
            return

        self.busy = True
        self.request_id += 1
        request = self.request_id

        self.show(
            title.upper()
            + "\n\nOperation in progress...\n\n"
            "Please wait."
        )

        def worker():
            try:
                result = action()
            except Exception as error:
                result = {
                    "success": False,
                    "error": str(error)
                }

            self.results.put(
                (request, title, result)
            )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def poll_results(self):
        import queue

        try:
            while True:
                request, title, result = (
                    self.results.get_nowait()
                )

                self.busy = False

                if request != self.request_id:
                    continue

                if (
                    isinstance(result, dict)
                    and "findings" in result
                ):
                    self.display_assessment(result)

                elif isinstance(result, dict):
                    success = result.get("success")

                    if success is True:
                        status = "Command completed"
                    elif success is False:
                        status = "Operation failed or unconfirmed"
                    else:
                        status = "Review required"

                    report = (
                        title.upper()
                        + "\n\n"
                        + status
                        + "\n\n"
                        + result.get("output", "")
                        + "\n"
                        + result.get("error", "")
                    )

                    self.show(report)

                else:
                    self.show(
                        title.upper()
                        + "\n\n"
                        + str(result)
                    )

        except queue.Empty:
            pass

        self.after(100, self.poll_results)

    def display_assessment(self, data):
        firewall = data.get("firewall")
        antivirus = data.get("antivirus")

        if isinstance(firewall, dict):
            firewall = (
                [] if "error" in firewall
                else [firewall]
            )

        if not isinstance(firewall, list):
            firewall = []

        profiles = {
            item.get("Name"): item.get("Enabled")
            for item in firewall
            if isinstance(item, dict)
        }

        expected = ["Domain", "Private", "Public"]

        enabled = sum(
            profiles.get(name) is True
            for name in expected
        )

        self.firewall_label.configure(
            text=(
    "Status unknown"
    if any(
        profiles.get(name) not in (True, False)
        for name in expected
    )
    else f"{enabled} of 3 enabled"
),
            text_color=(
                "#34D399" if enabled == 3
                else "#FBBF24"
            )
        )

        realtime = None

        if isinstance(antivirus, dict):
            realtime = antivirus.get(
                "RealTimeProtectionEnabled"
            )

        if realtime is True:
            label = "Enabled"
            color = "#34D399"

        elif realtime is False:
            label = "Disabled"
            color = "#FB7185"

        else:
            label = "Unknown"
            color = "#FBBF24"

        self.antivirus_label.configure(
            text=label,
            text_color=color
        )

        report = [
            "AEGIS SECURITY INTELLIGENCE",
            "=" * 40,
            "",
            f"Assessment: {data['timestamp']}",
            f"Review items: {data['warnings']}",
            f"Unknown checks: {data['unknown']}",
            "",
            "SECURITY FINDINGS",
            ""
        ]

        report.extend(data["findings"])

        report.extend([
            "",
            "RECOMMENDED ACTIONS",
            ""
        ])

        if realtime is False:
            report.extend([
                "Defender real-time protection is disabled.",
                "Confirm your active antivirus provider.",
                "Review settings in Windows Security.",
                "Follow your organization's security policy.",
                ""
            ])

        report.extend([
            "Keep antivirus definitions current.",
            "Review security alerts regularly.",
            "",
            "Assessment results do not guarantee "
            "that the system is free of threats."
        ])

        self.show("\n".join(report))


if __name__ == "__main__":
    app = AegisActive()
    app.mainloop()
