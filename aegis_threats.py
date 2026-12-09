
import customtkinter as ctk
import json
import os
import threading
import urllib.request
import webbrowser
from datetime import datetime
from tkinter import filedialog, messagebox

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

PURPLE = "#5038D0"
BACKGROUND = "#F5F6FA"
WHITE = "#FFFFFF"
TEXT = "#192034"
MUTED = "#697386"

CISA_URL = (
    "https://www.cisa.gov/sites/default/files/feeds/"
    "known_exploited_vulnerabilities.json"
)

DATA_DIR = os.path.join(
    os.getenv("LOCALAPPDATA") or os.path.expanduser("~"),
    "AEGIS"
)

os.makedirs(DATA_DIR, exist_ok=True)

CACHE = os.path.join(DATA_DIR, "global_threats.json")


class AegisThreats(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AEGIS | Global Threat Intelligence v0.8")
        self.geometry("1400x850")
        self.minsize(1000, 650)
        self.configure(fg_color=BACKGROUND)

        self.records = []
        self.filtered = []
        self.updated = "Not updated"
        self.busy = False

        self.build_interface()
        self.load_cache()

    def build_interface(self):

        sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=WHITE
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="AEGIS",
            font=("Segoe UI", 34, "bold"),
            text_color=PURPLE
        ).pack(pady=(35, 0))

        ctk.CTkLabel(
            sidebar,
            text="SECURITY WORKSPACE",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(pady=(0, 40))

        actions = [
            ("Threat Overview", self.show_all),
            ("Update Intelligence", self.update_feed),
            ("Ransomware Threats", self.show_ransomware),
            ("CISA Advisories", lambda: webbrowser.open(
                "https://www.cisa.gov/news-events/cybersecurity-advisories"
            )),
            ("NIST Vulnerabilities", lambda: webbrowser.open(
                "https://nvd.nist.gov/"
            )),
            ("MITRE ATT&CK", lambda: webbrowser.open(
                "https://attack.mitre.org/"
            )),
            ("Export Report", self.export_report)
        ]

        for name, command in actions:
            ctk.CTkButton(
                sidebar,
                text=name,
                command=command,
                anchor="w",
                height=45,
                fg_color="transparent",
                hover_color="#EDE9FC",
                text_color=TEXT,
                font=("Segoe UI", 14)
            ).pack(fill="x", padx=12, pady=5)

        ctk.CTkLabel(
            sidebar,
            text="INTELLIGENCE EDITION\nVERSION 0.8",
            text_color=MUTED
        ).pack(side="bottom", pady=25)

        main = ctk.CTkScrollableFrame(
            self,
            fg_color=BACKGROUND
        )
        main.pack(
            side="left",
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        ctk.CTkLabel(
            main,
            text="Global Threat Intelligence",
            font=("Segoe UI", 32, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=15, pady=(15, 0))

        ctk.CTkLabel(
            main,
            text="Research reported threats and known exploited vulnerabilities.",
            font=("Segoe UI", 15),
            text_color=MUTED
        ).pack(anchor="w", padx=15, pady=(0, 20))

        hero = ctk.CTkFrame(
            main,
            fg_color=PURPLE,
            corner_radius=18
        )
        hero.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(
            hero,
            text="AEGIS GLOBAL INTELLIGENCE",
            font=("Segoe UI", 26, "bold"),
            text_color=WHITE
        ).pack(anchor="w", padx=25, pady=(25, 5))

        ctk.CTkLabel(
            hero,
            text="Understand emerging risks. Make informed security decisions.",
            text_color=WHITE,
            font=("Segoe UI", 15)
        ).pack(anchor="w", padx=25, pady=5)

        self.update_button = ctk.CTkButton(
            hero,
            text="Retrieve Online Intelligence",
            command=self.update_feed,
            fg_color=WHITE,
            hover_color="#EDE9FC",
            text_color=PURPLE,
            height=42,
            font=("Segoe UI", 14, "bold")
        )
        self.update_button.pack(
            anchor="w",
            padx=25,
            pady=25
        )

        cards = ctk.CTkFrame(
            main,
            fg_color="transparent"
        )
        cards.pack(fill="x", padx=15, pady=15)

        self.total_label = self.metric(
            cards, "Known Exploited CVEs", "0"
        )

        self.ransom_label = self.metric(
            cards, "Known Ransomware Use", "0"
        )

        self.vendor_label = self.metric(
            cards, "Affected Vendors", "0"
        )

        self.status_label = ctk.CTkLabel(
            main,
            text="No intelligence loaded.",
            text_color=MUTED,
            wraplength=800,
            justify="left"
        )
        self.status_label.pack(anchor="w", padx=20)

        search_frame = ctk.CTkFrame(
            main,
            fg_color=WHITE,
            corner_radius=14
        )
        search_frame.pack(fill="x", padx=15, pady=15)

        self.search = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search CVE, vendor, product or vulnerability...",
            height=42
        )
        self.search.pack(
            side="left",
            fill="x",
            expand=True,
            padx=15,
            pady=15
        )

        self.search.bind(
            "<Return>",
            lambda event: self.search_records()
        )

        ctk.CTkButton(
            search_frame,
            text="Search",
            command=self.search_records,
            fg_color=PURPLE,
            height=42
        ).pack(side="left", padx=15)

        ctk.CTkLabel(
            main,
            text="Threat Intelligence Report",
            font=("Segoe UI", 23, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=10)

        self.report = ctk.CTkTextbox(
            main,
            height=440,
            fg_color=WHITE,
            text_color=TEXT,
            font=("Consolas", 13),
            wrap="word"
        )
        self.report.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        self.write_report(
            "AEGIS Global Threat Intelligence is ready.\n\n"
            "Select Retrieve Online Intelligence to download "
            "the official CISA vulnerability catalog.\n\n"
            "Catalog entries do not confirm local infections."
        )

    def metric(self, parent, title, value):

        card = ctk.CTkFrame(
            parent,
            fg_color=WHITE,
            corner_radius=15
        )
        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=6
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color=MUTED,
            font=("Segoe UI", 14)
        ).pack(pady=(20, 5))

        label = ctk.CTkLabel(
            card,
            text=value,
            text_color=PURPLE,
            font=("Segoe UI", 32, "bold")
        )
        label.pack(pady=(0, 20))

        return label

    def write_report(self, content):
        self.report.configure(state="normal")
        self.report.delete("1.0", "end")
        self.report.insert("end", content)
        self.report.configure(state="disabled")

    def load_cache(self):

        if not os.path.exists(CACHE):
            return

        try:
            with open(CACHE, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.records = data["records"]
            self.updated = data["updated"]

            self.refresh_metrics()
            self.show_all()

            self.status_label.configure(
                text=f"Cached intelligence | Retrieved: {self.updated}"
            )

        except Exception as error:
            self.status_label.configure(
                text=f"Cache unavailable: {error}"
            )

    def update_feed(self):

        if self.busy:
            return

        self.busy = True

        self.update_button.configure(
            state="disabled",
            text="Downloading intelligence..."
        )

        self.status_label.configure(
            text="Connecting to the official CISA database..."
        )

        threading.Thread(
            target=self.download_feed,
            daemon=True
        ).start()

    def download_feed(self):

        try:
            request = urllib.request.Request(
                CISA_URL,
                headers={"User-Agent": "AEGIS-Intelligence/0.8"}
            )

            with urllib.request.urlopen(
                request,
                timeout=45
            ) as response:
                data = json.load(response)

            records = data["vulnerabilities"]

            if not isinstance(records, list) or not records:
                raise ValueError("Invalid or empty catalog")

            updated = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            temporary = CACHE + ".tmp"

            with open(
                temporary, "w", encoding="utf-8"
            ) as file:
                json.dump(
                    {
                        "records": records,
                        "updated": updated
                    },
                    file,
                    indent=2
                )

            os.replace(temporary, CACHE)

            self.after(
                0,
                lambda: self.finish_update(records, updated)
            )

        except Exception as error:

            message = str(error)

            self.after(
                0,
                lambda: self.update_failed(message)
            )

    def finish_update(self, records, updated):

        self.records = records
        self.updated = updated
        self.busy = False

        self.update_button.configure(
            state="normal",
            text="Retrieve Online Intelligence"
        )

        self.refresh_metrics()
        self.show_all()

        self.status_label.configure(
            text=(
                f"Online update successful | "
                f"{len(records):,} records | {updated}"
            ),
            text_color="#087F5B"
        )

    def update_failed(self, error):

        self.busy = False

        self.update_button.configure(
            state="normal",
            text="Retrieve Online Intelligence"
        )

        self.status_label.configure(
            text=(
                f"Online update failed: {error}\n"
                f"Cached records: {len(self.records)} | "
                f"Last retrieval: {self.updated}"
            ),
            text_color="#B45309"
        )

    def refresh_metrics(self):

        ransomware = [
            record for record in self.records
            if record.get(
                "knownRansomwareCampaignUse"
            ) == "Known"
        ]

        vendors = {
            record.get("vendorProject")
            for record in self.records
            if record.get("vendorProject")
        }

        self.total_label.configure(
            text=f"{len(self.records):,}"
        )

        self.ransom_label.configure(
            text=f"{len(ransomware):,}"
        )

        self.vendor_label.configure(
            text=f"{len(vendors):,}"
        )

    def show_all(self):
        self.display_records(
            self.records,
            "Known Exploited Vulnerabilities"
        )

    def show_ransomware(self):

        records = [
            record for record in self.records
            if record.get(
                "knownRansomwareCampaignUse"
            ) == "Known"
        ]

        self.display_records(
            records,
            "Known Ransomware Campaign Use"
        )

    def search_records(self):

        query = self.search.get().strip().lower()

        records = [
            record for record in self.records
            if query in json.dumps(record).lower()
        ]

        self.display_records(
            records,
            f"Search Results: {query or 'All records'}"
        )

    def display_records(self, records, title):

        self.filtered = sorted(
            records,
            key=lambda item: item.get("dateAdded", ""),
            reverse=True
        )

        self.write_report(
            self.format_report(
                self.filtered[:100],
                title,
                len(self.filtered)
            )
        )

    def format_report(self, records, title, total):

        lines = [
            "AEGIS GLOBAL THREAT INTELLIGENCE REPORT",
            "=" * 60,
            title,
            f"Source: {CISA_URL}",
            f"Last retrieval: {self.updated}",
            f"Matching records: {total}",
            f"Records displayed: {len(records)}",
            "",
            "Known exploitation does not confirm local infection.",
            "Verify affected products and installed versions.",
            "CVSS severity is not supplied by this catalog.",
            ""
        ]

        for record in records:

            cve = record.get("cveID", "Unknown")

            lines.extend([
                "=" * 60,
                f"CVE: {cve}",
                f"Vendor: {record.get('vendorProject', 'Unknown')}",
                f"Product: {record.get('product', 'Unknown')}",
                "",
                f"Threat: {record.get('vulnerabilityName', '')}",
                "",
                f"Description: {record.get('shortDescription', '')}",
                "",
                "Classification: Known exploited vulnerability",
                "CVSS severity: Not provided",
                f"Ransomware use: {record.get('knownRansomwareCampaignUse', 'Unknown')}",
                f"Date added: {record.get('dateAdded', '')}",
                f"CISA remediation due date: {record.get('dueDate', '')}",
                "",
                "RECOMMENDED ACTION:",
                record.get("requiredAction", "Review vendor guidance."),
                "",
                f"Additional notes: {record.get('notes', '')}",
                f"NIST reference: https://nvd.nist.gov/vuln/detail/{cve}",
                ""
            ])

        if not records:
            lines.append("No matching records available.")

        return "\n".join(lines)

    def export_report(self):

        if not self.filtered:
            messagebox.showinfo(
                "AEGIS",
                "Load intelligence before exporting."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Report", "*.txt")],
            initialfile="AEGIS_Threat_Intelligence_Report.txt"
        )

        if not path:
            return

        try:
            content = self.format_report(
                self.filtered,
                "Exported Threat Intelligence",
                len(self.filtered)
            )

            with open(path, "w", encoding="utf-8") as file:
                file.write(content)

            messagebox.showinfo(
                "AEGIS",
                "Threat intelligence report exported successfully."
            )

        except OSError as error:
            messagebox.showerror("Export Failed", str(error))


if __name__ == "__main__":
    app = AegisThreats()
    app.mainloop()
