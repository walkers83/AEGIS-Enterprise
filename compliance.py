
import os
import sqlite3
import json
import uuid
import tempfile

from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone


FRAMEWORKS = {
    "NIST CSF 2.0": {
        "source": "https://www.nist.gov/cyberframework",
        "controls": [
            "Govern",
            "Identify",
            "Protect",
            "Detect",
            "Respond",
            "Recover"
        ]
    },
    "ISO 27001": {
        "source": "https://www.iso.org/isoiec-27001-information-security.html",
        "controls": [
            "Information security governance",
            "Risk management",
            "Access control",
            "Asset management",
            "Incident management",
            "Business continuity"
        ]
    },
    "HIPAA": {
        "source": "https://www.hhs.gov/hipaa/",
        "controls": [
            "Administrative safeguards",
            "Physical safeguards",
            "Technical safeguards",
            "Security risk analysis",
            "Breach notification review"
        ]
    },
    "PCI DSS": {
        "source": "https://www.pcisecuritystandards.org/",
        "controls": [
            "Network security",
            "Account data protection",
            "Access management",
            "Vulnerability management",
            "Security monitoring",
            "Security testing"
        ]
    }
}


POLICIES = {
    "Access Control": (
        "Apply least privilege, individual accounts, "
        "multifactor authentication and periodic "
        "access reviews."
    ),
    "Password Security": (
        "Require strong unique passwords, approved "
        "password managers and compromised credential "
        "response procedures."
    ),
    "Incident Response": (
        "Document detection, triage, containment, "
        "eradication, recovery and lessons learned. "
        "Require authorized approval for response actions."
    ),
    "Data Protection": (
        "Classify sensitive information, encrypt "
        "appropriate data and restrict unauthorized access."
    ),
    "Backup and Recovery": (
        "Maintain protected backups and regularly "
        "test restoration procedures."
    ),
    "Employee Security": (
        "Provide security awareness training, "
        "phishing reporting and acceptable use guidance."
    ),
    "Patch Management": (
        "Maintain an asset inventory and prioritize "
        "security updates according to verified risk."
    ),
    "Network Security": (
        "Maintain approved firewall rules, network "
        "segmentation and authorized monitoring."
    ),
    "Evidence Preservation": (
        "Preserve relevant logs and evidence, document "
        "custody and verify evidence integrity."
    ),
    "Breach Reporting": (
        "Escalate suspected breaches to authorized "
        "management and legal personnel. Determine "
        "applicable notification obligations."
    ),
    "Third Party Security": (
        "Review vendor access, contractual security "
        "requirements and supplier risks."
    ),
    "Business Continuity": (
        "Identify critical services, recovery objectives "
        "and business continuity responsibilities."
    )
}


def timestamp():
    return datetime.now(timezone.utc).isoformat()


class ComplianceEngine:

    def __init__(self, data_dir=None):

        base = Path(
            os.getenv("LOCALAPPDATA") or Path.home()
        )

        self.data_dir = Path(
            data_dir or base / "AEGIS" / "Compliance"
        )

        self.data_dir.mkdir(
            parents=True, exist_ok=True
        )

        self.db_path = self.data_dir / "compliance.db"

        self.initialize_database()

    def connect(self):

        connection = sqlite3.connect(
            self.db_path, timeout=15
        )

        connection.row_factory = sqlite3.Row

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        return connection

    def initialize_database(self):

        with closing(self.connect()) as db:

            db.executescript("""
                CREATE TABLE IF NOT EXISTS companies (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    industry TEXT,
                    contact TEXT,
                    created TEXT
                );

                CREATE TABLE IF NOT EXISTS assessments (
                    id TEXT PRIMARY KEY,
                    company_id TEXT NOT NULL,
                    framework TEXT NOT NULL,
                    control TEXT NOT NULL,
                    status TEXT NOT NULL,
                    notes TEXT,
                    updated TEXT,
                    UNIQUE(company_id, framework, control),
                    FOREIGN KEY(company_id)
                        REFERENCES companies(id)
                );

                CREATE TABLE IF NOT EXISTS risks (
                    id TEXT PRIMARY KEY,
                    company_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    likelihood INTEGER,
                    impact INTEGER,
                    score INTEGER,
                    severity TEXT,
                    action TEXT,
                    owner TEXT,
                    due_date TEXT,
                    status TEXT,
                    created TEXT,
                    FOREIGN KEY(company_id)
                        REFERENCES companies(id)
                );

                CREATE TABLE IF NOT EXISTS incidents (
                    id TEXT PRIMARY KEY,
                    company_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT,
                    response TEXT,
                    status TEXT,
                    created TEXT,
                    FOREIGN KEY(company_id)
                        REFERENCES companies(id)
                );

                CREATE TABLE IF NOT EXISTS company_policies (
                    company_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    updated TEXT,
                    PRIMARY KEY(company_id, title),
                    FOREIGN KEY(company_id)
                        REFERENCES companies(id)
                );
            """)

            db.commit()

    def query(self, sql, parameters=()):

        with closing(self.connect()) as db:

            rows = db.execute(
                sql, parameters
            ).fetchall()

            return [dict(row) for row in rows]

    def create_company(
        self, name, industry="", contact=""
    ):

        if not name.strip():
            raise ValueError("Company name is required.")

        company_id = str(uuid.uuid4())

        with closing(self.connect()) as db:

            db.execute(
                """
                INSERT INTO companies
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    company_id,
                    name.strip(),
                    industry,
                    contact,
                    timestamp()
                )
            )

            db.commit()

        return company_id

    def list_companies(self):

        return self.query(
            "SELECT * FROM companies ORDER BY name"
        )

    def get_company(self, company_id):

        records = self.query(
            "SELECT * FROM companies WHERE id = ?",
            (company_id,)
        )

        if not records:
            raise ValueError("Company not found.")

        return records[0]

    def frameworks(self):

        return FRAMEWORKS

    def policy_templates(self):

        return POLICIES.copy()

    def save_policy(
        self, company_id, title, content
    ):

        self.get_company(company_id)

        if not title.strip() or not content.strip():
            raise ValueError(
                "Policy title and content are required."
            )

        with closing(self.connect()) as db:

            db.execute(
                """
                INSERT INTO company_policies
                VALUES (?, ?, ?, ?)
                ON CONFLICT(company_id, title)
                DO UPDATE SET
                    content = excluded.content,
                    updated = excluded.updated
                """,
                (
                    company_id,
                    title,
                    content,
                    timestamp()
                )
            )

            db.commit()

    def company_policies(self, company_id):

        return self.query(
            """
            SELECT * FROM company_policies
            WHERE company_id = ?
            ORDER BY title
            """,
            (company_id,)
        )

    def save_assessment(
        self,
        company_id,
        framework,
        control,
        status,
        notes=""
    ):

        self.get_company(company_id)

        if framework not in FRAMEWORKS:
            raise ValueError("Unknown framework.")

        if control not in FRAMEWORKS[framework]["controls"]:
            raise ValueError("Unknown control.")

        allowed = [
            "Not assessed",
            "Implemented",
            "Partial",
            "Not implemented",
            "Not applicable"
        ]

        if status not in allowed:
            raise ValueError("Invalid assessment status.")

        if status == "Not applicable" and not notes.strip():
            raise ValueError(
                "Document why this control is not applicable."
            )

        with closing(self.connect()) as db:

            db.execute(
                """
                INSERT INTO assessments
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(company_id, framework, control)
                DO UPDATE SET
                    status = excluded.status,
                    notes = excluded.notes,
                    updated = excluded.updated
                """,
                (
                    str(uuid.uuid4()),
                    company_id,
                    framework,
                    control,
                    status,
                    notes,
                    timestamp()
                )
            )

            db.commit()

    def assessments(self, company_id):

        return self.query(
            """
            SELECT * FROM assessments
            WHERE company_id = ?
            ORDER BY framework, control
            """,
            (company_id,)
        )

    def assessment_summary(
        self, company_id, framework
    ):

        self.get_company(company_id)

        controls = FRAMEWORKS[framework]["controls"]

        records = {
            row["control"]: row["status"]
            for row in self.assessments(company_id)
            if row["framework"] == framework
        }

        statuses = [
            records.get(control, "Not assessed")
            for control in controls
        ]

        applicable = len(controls) - statuses.count(
            "Not applicable"
        )

        implemented = statuses.count("Implemented")

        score = (
            round(implemented / applicable * 100, 1)
            if applicable else None
        )

        return {
            "framework": framework,
            "total_topics": len(controls),
            "implemented": implemented,
            "partial": statuses.count("Partial"),
            "not_implemented": statuses.count(
                "Not implemented"
            ),
            "not_assessed": statuses.count(
                "Not assessed"
            ),
            "not_applicable": statuses.count(
                "Not applicable"
            ),
            "implementation_percentage": score,
            "notice": (
                "Internal readiness indicator only. "
                "Not a compliance certification."
            )
        }

    def add_risk(
        self,
        company_id,
        title,
        description,
        likelihood,
        impact,
        action="",
        owner="",
        due_date=""
    ):

        self.get_company(company_id)

        if not title.strip():
            raise ValueError("Risk title is required.")

        likelihood = int(likelihood)
        impact = int(impact)

        if not (
            1 <= likelihood <= 5
            and 1 <= impact <= 5
        ):
            raise ValueError(
                "Likelihood and impact must be 1 to 5."
            )

        score = likelihood * impact

        if score >= 20:
            severity = "Critical"
        elif score >= 12:
            severity = "High"
        elif score >= 6:
            severity = "Medium"
        else:
            severity = "Low"

        risk_id = str(uuid.uuid4())

        with closing(self.connect()) as db:

            db.execute(
                """
                INSERT INTO risks
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    risk_id,
                    company_id,
                    title,
                    description,
                    likelihood,
                    impact,
                    score,
                    severity,
                    action,
                    owner,
                    due_date,
                    "Open",
                    timestamp()
                )
            )

            db.commit()

        return risk_id

    def risks(self, company_id):

        return self.query(
            """
            SELECT * FROM risks
            WHERE company_id = ?
            ORDER BY score DESC
            """,
            (company_id,)
        )

    def update_risk_status(
        self, risk_id, status
    ):

        allowed = [
            "Open",
            "In progress",
            "Mitigated",
            "Accepted",
            "Closed"
        ]

        if status not in allowed:
            raise ValueError("Invalid risk status.")

        with closing(self.connect()) as db:

            result = db.execute(
                "UPDATE risks SET status = ? WHERE id = ?",
                (status, risk_id)
            )

            if result.rowcount == 0:
                raise ValueError("Risk not found.")

            db.commit()

    def record_incident(
        self,
        company_id,
        title,
        description,
        response="",
        status="Open"
    ):

        self.get_company(company_id)

        if not title.strip():
            raise ValueError("Incident title is required.")

        incident_id = str(uuid.uuid4())

        with closing(self.connect()) as db:

            db.execute(
                """
                INSERT INTO incidents
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    incident_id,
                    company_id,
                    title,
                    description,
                    response,
                    status,
                    timestamp()
                )
            )

            db.commit()

        return incident_id

    def incidents(self, company_id):

        return self.query(
            """
            SELECT * FROM incidents
            WHERE company_id = ?
            ORDER BY created DESC
            """,
            (company_id,)
        )

    def statistics(self, company_id):

        risks = self.risks(company_id)
        incidents = self.incidents(company_id)

        return {
            "assessments": len(
                self.assessments(company_id)
            ),
            "risks": len(risks),
            "critical_open_risks": sum(
                1 for risk in risks
                if risk["severity"] == "Critical"
                and risk["status"] in [
                    "Open", "In progress"
                ]
            ),
            "incidents": len(incidents),
            "custom_policies": len(
                self.company_policies(company_id)
            )
        }

    def action_plan(self, company_id):

        return [
            {
                "priority": risk["severity"],
                "finding": risk["title"],
                "recommended_action": (
                    risk["action"]
                    or "Review and assign corrective action."
                ),
                "owner": risk["owner"] or "Unassigned",
                "due_date": risk["due_date"] or "Not assigned",
                "status": risk["status"]
            }
            for risk in self.risks(company_id)
            if risk["status"] in [
                "Open", "In progress"
            ]
        ]

    def report_data(self, company_id):

        return {
            "product": "AEGIS Business Compliance",
            "generated": timestamp(),
            "classification": "Confidential",
            "company": self.get_company(company_id),
            "statistics": self.statistics(company_id),
            "assessments": self.assessments(company_id),
            "risks": self.risks(company_id),
            "incidents": self.incidents(company_id),
            "company_policies": self.company_policies(
                company_id
            ),
            "action_plan": self.action_plan(company_id),
            "reference_sources": {
                name: data["source"]
                for name, data in FRAMEWORKS.items()
            },
            "limitations": (
                "Illustrative assessment topics, not a "
                "complete regulatory checklist. "
                "Human review and evidence validation "
                "are required."
            )
        }

    def report(self, company_id):

        data = self.report_data(company_id)

        lines = [
            "AEGIS BUSINESS SECURITY REPORT",
            "=" * 45,
            "CONFIDENTIAL",
            "",
            f"Generated: {data['generated']}",
            f"Company: {data['company']['name']}",
            f"Industry: {data['company']['industry']}",
            "",
            "EXECUTIVE SUMMARY",
            "-" * 45
        ]

        for key, value in data["statistics"].items():

            lines.append(
                f"{key.replace('_', ' ').title()}: {value}"
            )

        sections = [
            ("SECURITY ASSESSMENTS", "assessments"),
            ("RISK REGISTER", "risks"),
            ("INCIDENT HISTORY", "incidents"),
            ("COMPANY POLICIES", "company_policies"),
            ("CORRECTIVE ACTION PLAN", "action_plan"),
            ("REFERENCE SOURCES", "reference_sources")
        ]

        for heading, key in sections:

            lines.extend([
                "",
                heading,
                "-" * 45,
                json.dumps(
                    data[key],
                    indent=2,
                    ensure_ascii=False
                )
            ])

        lines.extend([
            "",
            "IMPORTANT LIMITATIONS",
            data["limitations"]
        ])

        return "\n".join(lines)

    def export_report(
        self, company_id, filename=None
    ):

        self.get_company(company_id)

        path = Path(
            filename or self.data_dir /
            f"AEGIS_Report_{uuid.uuid4().hex[:8]}.txt"
        )

        path.parent.mkdir(
            parents=True, exist_ok=True
        )

        if path.suffix.lower() == ".json":

            content = json.dumps(
                self.report_data(company_id),
                indent=2,
                ensure_ascii=False
            )

        else:

            content = self.report(company_id)

        path.write_text(
            content, encoding="utf-8"
        )

        return str(path)


def self_test():

    print("Running isolated compliance self-test...")

    with tempfile.TemporaryDirectory() as folder:

        engine = ComplianceEngine(folder)

        company = engine.create_company(
            "AEGIS Test Company",
            "Information Technology"
        )

        assert engine.get_company(company)["name"] == (
            "AEGIS Test Company"
        )

        print("Company profiles: PASSED")

        engine.save_policy(
            company,
            "Access Control",
            POLICIES["Access Control"]
        )

        assert len(engine.company_policies(company)) == 1

        print("Company policies: PASSED")

        engine.save_assessment(
            company,
            "NIST CSF 2.0",
            "Protect",
            "Implemented",
            "Synthetic test record"
        )

        assert len(engine.assessments(company)) == 1

        print("Security assessments: PASSED")

        risk = engine.add_risk(
            company,
            "Test security finding",
            "Synthetic test risk",
            5,
            4,
            "Review security controls",
            "IT Department"
        )

        assert engine.risks(company)[0]["score"] == 20

        print("Risk assessment: PASSED")

        assert len(engine.action_plan(company)) == 1

        print("Corrective action plan: PASSED")

        engine.record_incident(
            company,
            "Test incident",
            "Synthetic incident record",
            "Test response",
            "Resolved"
        )

        assert len(engine.incidents(company)) == 1

        print("Incident reporting: PASSED")

        engine.update_risk_status(
            risk, "Mitigated"
        )

        assert not engine.action_plan(company)

        print("Risk status updates: PASSED")

        report = engine.export_report(company)

        assert Path(report).exists()

        print("Text report export: PASSED")

        json_report = engine.export_report(
            company,
            Path(folder) / "report.json"
        )

        assert json.loads(
            Path(json_report).read_text(
                encoding="utf-8"
            )
        )["company"]["id"] == company

        print("JSON report export: PASSED")

    engine = ComplianceEngine()

    print()
    print("BUSINESS COMPLIANCE ENGINE OPERATIONAL")
    print(f"Database: {engine.db_path}")
    print("No test records saved to live database.")
    print("Professional compliance review is required.")


if __name__ == "__main__":
    self_test()
