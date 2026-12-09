
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pprint import pformat
from compliance import ComplianceEngine


class ComplianceApp:
    def __init__(self, root):
        self.root = root
        self.engine = ComplianceEngine()
        self.root.title("AEGIS | Business Compliance v1.1")
        self.root.geometry("1350x850")
        self.root.configure(bg="#F3F4F8")

        self.purple = "#5036CC"
        self.company_id = tk.StringVar()

        sidebar = tk.Frame(root, bg="white", width=245)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="AEGIS",
            font=("Segoe UI", 32, "bold"),
            fg=self.purple, bg="white"
        ).pack(pady=(35, 5))

        tk.Label(
            sidebar, text="SECURITY WORKSPACE",
            bg="white", fg="#64748B"
        ).pack(pady=(0, 30))

        menu = [
            ("Compliance Overview", self.overview),
            ("Create Company", self.create_company),
            ("Company Profiles", self.companies),
            ("Security Frameworks", self.frameworks),
            ("Compliance Assessment", self.assessment),
            ("Business Policies", self.policies),
            ("Create Policy", self.create_policy),
            ("Risk Register", self.risks),
            ("Add Business Risk", self.add_risk),
            ("Update Risk Status", self.update_risk),
            ("Record Incident", self.incident),
            ("Mitigation Action Plan", self.action_plan),
            ("Executive Report", self.report),
            ("Export Report", self.export_report),
        ]

        for title, command in menu:
            tk.Button(
                sidebar, text=title,
                command=lambda f=command: self.run(f),
                anchor="w", padx=20,
                font=("Segoe UI", 11),
                bg="white", fg="#172033",
                relief="flat", cursor="hand2"
            ).pack(fill="x", pady=3)

        main = tk.Frame(root, bg="#F3F4F8")
        main.pack(side="left", fill="both",
                  expand=True, padx=25, pady=20)

        tk.Label(
            main, text="Business Compliance Center",
            font=("Segoe UI", 27, "bold"),
            bg="#F3F4F8", fg="#172033"
        ).pack(anchor="w")

        tk.Label(
            main,
            text="Governance. Risk Management. Compliance.",
            font=("Segoe UI", 12),
            bg="#F3F4F8", fg="#64748B"
        ).pack(anchor="w", pady=(5, 20))

        banner = tk.Frame(main, bg=self.purple)
        banner.pack(fill="x")

        tk.Label(
            banner, text="AEGIS BUSINESS COMPLIANCE",
            font=("Segoe UI", 24, "bold"),
            bg=self.purple, fg="white"
        ).pack(anchor="w", padx=25, pady=(25, 8))

        tk.Label(
            banner,
            text="Protect business operations and document security readiness.",
            font=("Segoe UI", 12),
            bg=self.purple, fg="white"
        ).pack(anchor="w", padx=25, pady=(0, 25))

        selection = tk.Frame(main, bg="white")
        selection.pack(fill="x", pady=15)

        tk.Label(
            selection, text="Active Company ID:",
            font=("Segoe UI", 11, "bold"),
            bg="white"
        ).pack(side="left", padx=12, pady=15)

        ttk.Entry(
            selection, textvariable=self.company_id
        ).pack(side="left", fill="x", expand=True, padx=8)

        ttk.Button(
            selection, text="Load Company",
            command=lambda: self.run(self.overview)
        ).pack(side="left", padx=12)

        self.heading = tk.Label(
            main, text="Compliance Report",
            font=("Segoe UI", 21, "bold"),
            bg="#F3F4F8", fg="#172033"
        )
        self.heading.pack(anchor="w", pady=10)

        output_frame = tk.Frame(main, bg="white")
        output_frame.pack(fill="both", expand=True)

        scroll = ttk.Scrollbar(output_frame)
        scroll.pack(side="right", fill="y")

        self.output = tk.Text(
            output_frame, wrap="word",
            font=("Consolas", 11),
            bg="white", fg="#172033",
            relief="flat", padx=15, pady=15,
            yscrollcommand=scroll.set
        )
        self.output.pack(fill="both", expand=True)
        scroll.config(command=self.output.yview)

        self.show(
            "Compliance Overview",
            "AEGIS BUSINESS COMPLIANCE CENTER\n"
            "================================\n\n"
            "Compliance engine initialized.\n\n"
            "Create a company or open Company Profiles.\n"
            "Enter the company ID to manage its records.\n\n"
            "Professional compliance review is required."
        )

    def run(self, function):
        try:
            function()
        except Exception as error:
            messagebox.showerror("AEGIS", str(error))

    def show(self, title, data):
        self.heading.config(text=title)
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        text = data if isinstance(data, str) else pformat(data)
        self.output.insert("end", text)
        self.output.config(state="disabled")

    def active_company(self):
        value = self.company_id.get().strip()
        if not value:
            raise ValueError("Enter an active company ID first.")
        return int(value) if value.isdecimal() else value

    def ask(self, title, prompt):
        value = simpledialog.askstring(
            title, prompt, parent=self.root
        )
        if value is None:
            raise ValueError("Operation cancelled.")
        return value.strip()

    def overview(self):
        company = self.active_company()
        self.show(
            "Compliance Overview",
            self.engine.statistics(company)
        )

    def create_company(self):
        name = self.ask("Company", "Company name:")
        if not name:
            raise ValueError("Company name is required.")

        industry = self.ask("Company", "Industry:")
        contact = self.ask("Company", "Security contact:")

        result = self.engine.create_company(
            name, industry, contact
        )

        if isinstance(result, (str, int)):
            self.company_id.set(str(result))

        self.show("Company Created", result)

    def companies(self):
        self.show(
            "Company Profiles",
            self.engine.list_companies()
        )

    def frameworks(self):
        self.show(
            "Security Frameworks",
            self.engine.frameworks()
        )

    def assessment(self):
        company = self.active_company()
        framework = self.ask("Assessment", "Framework name:")
        control = self.ask("Assessment", "Control identifier:")
        status = self.ask("Assessment", "Assessment status:")
        notes = self.ask("Assessment", "Evidence and notes:")

        result = self.engine.save_assessment(
            company, framework, control, status, notes
        )
        self.show("Assessment Saved", result)

    def policies(self):
        self.show(
            "Business Policies",
            self.engine.company_policies(
                self.active_company()
            )
        )

    def create_policy(self):
        company = self.active_company()
        title = self.ask("Policy", "Policy title:")

        window = tk.Toplevel(self.root)
        window.title("AEGIS | Business Policy Editor")
        window.geometry("800x600")

        editor = tk.Text(
            window, wrap="word",
            font=("Segoe UI", 12)
        )
        editor.pack(fill="both", expand=True, padx=15, pady=15)

        editor.insert(
            "1.0",
            "Purpose:\n\n"
            "Scope:\n\n"
            "Security Requirements:\n\n"
            "Responsibilities:\n\n"
            "Incident Response:\n\n"
            "Review and Approval:\n"
        )

        def save():
            try:
                content = editor.get("1.0", "end").strip()
                result = self.engine.save_policy(
                    company, title, content
                )
                self.show("Policy Saved", result)
                window.destroy()
            except Exception as error:
                messagebox.showerror("AEGIS", str(error))

        ttk.Button(
            window, text="Save Business Policy",
            command=save
        ).pack(pady=12)

    def risks(self):
        self.show(
            "Business Risk Register",
            self.engine.risks(self.active_company())
        )

    def add_risk(self):
        company = self.active_company()
        title = self.ask("Risk", "Risk title:")
        description = self.ask("Risk", "Risk description:")

        likelihood = simpledialog.askinteger(
            "Risk", "Likelihood (1-5):",
            minvalue=1, maxvalue=5
        )
        impact = simpledialog.askinteger(
            "Risk", "Impact (1-5):",
            minvalue=1, maxvalue=5
        )

        if likelihood is None or impact is None:
            return

        action = self.ask("Risk", "Mitigation action:")
        owner = self.ask("Risk", "Responsible owner:")
        due = self.ask("Risk", "Due date (YYYY-MM-DD):")

        result = self.engine.add_risk(
            company, title, description,
            likelihood, impact, action, owner, due
        )
        self.show("Business Risk Recorded", result)

    def update_risk(self):
        risk_id = self.ask("Risk", "Risk ID:")
        if risk_id.isdecimal():
            risk_id = int(risk_id)

        status = self.ask("Risk", "New risk status:")

        self.show(
            "Risk Status Updated",
            self.engine.update_risk_status(risk_id, status)
        )

    def incident(self):
        company = self.active_company()
        title = self.ask("Incident", "Incident title:")
        description = self.ask("Incident", "Description:")
        response = self.ask("Incident", "Response actions:")

        result = self.engine.record_incident(
            company, title, description, response, "Open"
        )
        self.show("Security Incident Recorded", result)

    def action_plan(self):
        self.show(
            "Mitigation Action Plan",
            self.engine.action_plan(self.active_company())
        )

    def report(self):
        self.show(
            "Executive Compliance Report",
            self.engine.report(self.active_company())
        )

    def export_report(self):
        path = self.engine.export_report(
            self.active_company()
        )
        self.show("Report Exported", str(path))
        messagebox.showinfo(
            "AEGIS", f"Report exported:\n{path}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = ComplianceApp(root)
    root.mainloop()
