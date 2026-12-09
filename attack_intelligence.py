
import os
import json
import sqlite3
import ipaddress
import urllib.request
from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing


class AttackIntelligenceEngine:

    def __init__(self, data_dir=None):
        self.data_dir = Path(data_dir or (
            Path(os.getenv("LOCALAPPDATA", str(Path.home())))
            / "AEGIS" / "AttackIntelligence"
        ))

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.data_dir / "attacks.db"
        self.initialize_database()

    def initialize_database(self):
        with closing(sqlite3.connect(self.db_path)) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    source_ip TEXT,
                    destination_ip TEXT,
                    attack_type TEXT,
                    severity TEXT,
                    description TEXT,
                    status TEXT,
                    policy TEXT
                )
            """)
            db.commit()

    def timestamp(self):
        return datetime.now(timezone.utc).isoformat()

    def validate_ip(self, address):
        return str(ipaddress.ip_address(address.strip()))

    def classify_ip(self, address):
        ip = ipaddress.ip_address(address)

        if ip.is_loopback:
            return "Loopback address"

        if ip.is_link_local:
            return "Link-local address"

        if ip.is_multicast:
            return "Multicast address"

        if ip.is_global:
            return "Public IP address"

        return "Non-public or reserved address"

    def lookup_ip(self, address):
        address = self.validate_ip(address)
        ip = ipaddress.ip_address(address)

        result = {
            "ip": address,
            "classification": self.classify_ip(address),
            "timestamp": self.timestamp()
        }

        if not ip.is_global:
            result["status"] = "External lookup skipped"
            return result

        url = f"https://ipwho.is/{address}"

        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "AEGIS/1.0"}
            )

            with urllib.request.urlopen(
                request, timeout=15
            ) as response:
                data = json.loads(response.read())

            if not data.get("success"):
                result["status"] = "Lookup unavailable"
                return result

            connection = data.get("connection") or {}

            result.update({
                "status": "Lookup completed",
                "country": data.get("country"),
                "region": data.get("region"),
                "city": data.get("city"),
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "isp": connection.get("isp"),
                "organization": connection.get("org"),
                "asn": connection.get("asn"),
                "source": "https://ipwho.is/",
                "confidence": "Approximate network location"
            })

        except Exception as error:
            result["status"] = "Online lookup failed"
            result["error"] = str(error)

        return result

    def record_incident(
        self,
        source_ip,
        destination_ip,
        attack_type,
        severity,
        description,
        policy="Pending policy review"
    ):
        source_ip = self.validate_ip(source_ip)
        destination_ip = self.validate_ip(destination_ip)

        severity = severity.upper()

        if severity not in (
            "LOW", "MEDIUM", "HIGH", "CRITICAL"
        ):
            raise ValueError("Invalid severity")

        with closing(sqlite3.connect(self.db_path)) as db:
            cursor = db.execute("""
                INSERT INTO incidents (
                    timestamp,
                    source_ip,
                    destination_ip,
                    attack_type,
                    severity,
                    description,
                    status,
                    policy
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                self.timestamp(),
                source_ip,
                destination_ip,
                attack_type,
                severity,
                description,
                "UNDER REVIEW",
                policy
            ))

            db.commit()
            return cursor.lastrowid

    def history(self, address=None):
        with closing(sqlite3.connect(self.db_path)) as db:
            db.row_factory = sqlite3.Row

            if address:
                address = self.validate_ip(address)

                rows = db.execute("""
                    SELECT * FROM incidents
                    WHERE source_ip = ?
                    OR destination_ip = ?
                    ORDER BY id DESC
                """, (address, address)).fetchall()

            else:
                rows = db.execute("""
                    SELECT * FROM incidents
                    ORDER BY id DESC
                """).fetchall()

            return [dict(row) for row in rows]

    def statistics(self):
        incidents = self.history()

        return {
            "total_incidents": len(incidents),
            "critical": sum(
                i["severity"] == "CRITICAL"
                for i in incidents
            ),
            "high": sum(
                i["severity"] == "HIGH"
                for i in incidents
            ),
            "unique_sources": len({
                i["source_ip"] for i in incidents
            })
        }

    def reputation_links(self, address):
        address = self.validate_ip(address)

        if not ipaddress.ip_address(address).is_global:
            return {}

        return {
            "VirusTotal":
                f"https://www.virustotal.com/gui/ip-address/{address}",

            "AbuseIPDB":
                f"https://www.abuseipdb.com/check/{address}",

            "RIPEstat":
                f"https://stat.ripe.net/{address}"
        }

    def defensive_actions(self):
        return [
            "Preserve original security logs.",
            "Verify source and destination addresses.",
            "Correlate firewall and endpoint events.",
            "Review authentication activity.",
            "Assess affected systems and business impact.",
            "Escalate according to company policy.",
            "Obtain authorization before containment.",
            "Document remediation and recovery.",
            "Verify recovery before closing the incident."
        ]

    def policy_report(self):
        lines = [
            "AEGIS BUSINESS SECURITY POLICY REPORT",
            "=" * 50,
            f"Generated: {self.timestamp()}",
            "",
            "RECOMMENDED POLICY REVIEW AREAS",
            "",
            "1. Incident response and escalation",
            "2. Access control and authentication",
            "3. Network security and monitoring",
            "4. Evidence preservation",
            "5. Data protection and privacy",
            "6. Business continuity and recovery",
            "7. Security awareness and training",
            "8. Vulnerability and patch management",
            "",
            "REFERENCE FRAMEWORKS",
            "NIST Cybersecurity Framework",
            "NIST Incident Response Guidance",
            "CIS Critical Security Controls",
            "",
            "RECOMMENDED ACTIONS"
        ]

        for action in self.defensive_actions():
            lines.append(f"- {action}")

        lines.extend([
            "",
            "Company-specific policy review is required.",
            "This report does not certify compliance."
        ])

        return "\n".join(lines)

    def report(self):
        stats = self.statistics()

        lines = [
            "AEGIS ATTACK ORIGIN INTELLIGENCE",
            "=" * 50,
            f"Generated: {self.timestamp()}",
            "",
            f"Total incidents: {stats['total_incidents']}",
            f"Critical incidents: {stats['critical']}",
            f"High severity: {stats['high']}",
            f"Unique sources: {stats['unique_sources']}",
            "",
            "INCIDENT HISTORY",
            "-" * 50
        ]

        for incident in self.history():
            for key, value in incident.items():
                lines.append(f"{key}: {value}")

            lines.append("-" * 50)

        lines.extend([
            "",
            self.policy_report(),
            "",
            "INTELLIGENCE LIMITATIONS",
            "IP locations are approximate.",
            "VPNs and proxies may obscure attack origins.",
            "IP ownership does not establish attacker identity.",
            "Human verification is required."
        ])

        return "\n".join(lines)

    def export_report(self, filename=None):
        if filename is None:
            filename = self.data_dir / (
                "attack_report_"
                + datetime.now().strftime("%Y%m%d_%H%M%S")
                + ".txt"
            )

        path = Path(filename)
        path.write_text(self.report(), encoding="utf-8")
        return str(path)


if __name__ == "__main__":
    from tempfile import TemporaryDirectory

    print("AEGIS ATTACK ORIGIN INTELLIGENCE v1.0")
    print("=" * 50)
    print("Running isolated self-test...")
    print()

    with TemporaryDirectory() as directory:
        engine = AttackIntelligenceEngine(directory)

        engine.record_incident(
            "192.0.2.10",
            "192.0.2.20",
            "Simulated security incident",
            "HIGH",
            "Training data only"
        )

        assert engine.statistics()["total_incidents"] == 1
        assert len(engine.history("192.0.2.10")) == 1

        print("IP validation: PASSED")
        print("Incident database: PASSED")
        print("Attack history: PASSED")
        print("Incident statistics: PASSED")

        report_path = engine.export_report()
        assert Path(report_path).exists()

        print("Report generation: PASSED")
        print("Report export: PASSED")

    engine = AttackIntelligenceEngine()

    print()
    print("ATTACK INTELLIGENCE ENGINE OPERATIONAL")
    print(f"Database: {engine.db_path}")
    print("Online IP lookup requires internet access.")
    print("No simulated incidents saved to live database.")
