
import json
import os
import re
import sqlite3
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import datetime, timezone


class ThreatIntelligenceEngine:

    CISA_URL = (
        "https://www.cisa.gov/sites/default/files/feeds/"
        "known_exploited_vulnerabilities.json"
    )

    NVD_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"

    def __init__(self):
        base = Path(os.getenv("LOCALAPPDATA", str(Path.home())))
        self.folder = base / "AEGIS"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.database = self.folder / "threat_intelligence.db"
        self.initialize_database()

    def initialize_database(self):
        with sqlite3.connect(self.database) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS threats (
                    cve TEXT PRIMARY KEY,
                    vendor TEXT,
                    product TEXT,
                    title TEXT,
                    description TEXT,
                    date_added TEXT,
                    due_date TEXT,
                    ransomware TEXT,
                    action TEXT,
                    source TEXT,
                    updated TEXT
                )
            """)

    def timestamp(self):
        return datetime.now(timezone.utc).isoformat()

    def fetch_json(self, url):
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "AEGIS-Threat-Intelligence/0.8",
                "Accept": "application/json"
            }
        )

        with urllib.request.urlopen(
            request, timeout=30
        ) as response:
            return json.loads(response.read().decode("utf-8"))

    def update_cisa(self):
        data = self.fetch_json(self.CISA_URL)
        vulnerabilities = data["vulnerabilities"]

        if not vulnerabilities:
            raise ValueError("CISA returned an empty catalog.")

        updated = self.timestamp()

        with sqlite3.connect(self.database) as conn:
            for item in vulnerabilities:
                conn.execute("""
                    INSERT OR REPLACE INTO threats
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    item.get("cveID"),
                    item.get("vendorProject"),
                    item.get("product"),
                    item.get("vulnerabilityName"),
                    item.get("shortDescription"),
                    item.get("dateAdded"),
                    item.get("dueDate"),
                    item.get("knownRansomwareCampaignUse"),
                    item.get("requiredAction"),
                    self.CISA_URL,
                    updated
                ))

        return len(vulnerabilities)

    def search_threats(self, keyword="", limit=50):
        term = "%" + keyword + "%"

        with sqlite3.connect(self.database) as conn:
            conn.row_factory = sqlite3.Row

            rows = conn.execute("""
                SELECT * FROM threats
                WHERE cve LIKE ?
                   OR vendor LIKE ?
                   OR product LIKE ?
                   OR title LIKE ?
                   OR description LIKE ?
                ORDER BY date_added DESC
                LIMIT ?
            """, (
                term, term, term, term, term, limit
            )).fetchall()

        return [dict(row) for row in rows]

    def lookup_cve(self, cve_id):
        cve_id = cve_id.strip().upper()

        if not re.fullmatch(r"CVE-\d{4}-\d{4,}", cve_id):
            raise ValueError("Enter a valid CVE identifier.")

        params = urllib.parse.urlencode({
            "cveId": cve_id
        })

        data = self.fetch_json(
            self.NVD_URL + "?" + params
        )

        results = []

        for entry in data.get("vulnerabilities", []):
            cve = entry.get("cve", {})

            description = next(
                (
                    item["value"]
                    for item in cve.get("descriptions", [])
                    if item.get("lang") == "en"
                ),
                "Description unavailable."
            )

            scores = []

            for group in cve.get("metrics", {}).values():
                for metric in group:
                    cvss = metric.get("cvssData", {})

                    scores.append({
                        "version": cvss.get("version"),
                        "score": cvss.get("baseScore"),
                        "severity": cvss.get(
                            "baseSeverity",
                            metric.get("baseSeverity", "Unknown")
                        )
                    })

            results.append({
                "cve": cve.get("id"),
                "description": description,
                "published": cve.get("published"),
                "modified": cve.get("lastModified"),
                "scores": scores,
                "references": [
                    item.get("url")
                    for item in cve.get("references", [])
                ],
                "source": (
                    "https://nvd.nist.gov/vuln/detail/"
                    + cve_id
                ),
                "retrieved": self.timestamp()
            })

        return results

    def statistics(self):
        with sqlite3.connect(self.database) as conn:

            total = conn.execute(
                "SELECT COUNT(*) FROM threats"
            ).fetchone()[0]

            ransomware = conn.execute("""
                SELECT COUNT(*) FROM threats
                WHERE ransomware = 'Known'
            """).fetchone()[0]

            vendors = conn.execute("""
                SELECT COUNT(DISTINCT vendor)
                FROM threats
            """).fetchone()[0]

            updated = conn.execute("""
                SELECT MAX(updated) FROM threats
            """).fetchone()[0]

        return {
            "total": total,
            "ransomware": ransomware,
            "vendors": vendors,
            "updated": updated or "Never"
        }

    def report(self, keyword="", limit=10):
        stats = self.statistics()

        lines = [
            "AEGIS GLOBAL THREAT INTELLIGENCE",
            "=" * 55,
            "",
            f"Generated: {self.timestamp()}",
            "Source: CISA KEV Catalog",
            f"Source URL: {self.CISA_URL}",
            f"Database: {self.database}",
            "",
            f"Known exploited vulnerabilities: {stats['total']}",
            f"Known ransomware associations: {stats['ransomware']}",
            f"Vendors represented: {stats['vendors']}",
            f"Last successful update: {stats['updated']}",
            "",
            "VULNERABILITY INTELLIGENCE",
            "=" * 55
        ]

        threats = self.search_threats(keyword, limit)

        if not threats:
            lines.append("No matching cached records.")

        for threat in threats:
            lines.extend([
                "",
                f"CVE: {threat['cve']}",
                f"Vendor: {threat['vendor']}",
                f"Product: {threat['product']}",
                f"Threat: {threat['title']}",
                f"Description: {threat['description']}",
                f"Date added: {threat['date_added']}",
                f"CISA due date: {threat['due_date']}",
                f"Ransomware: {threat['ransomware']}",
                f"Recommended action: {threat['action']}",
                f"Reference: https://nvd.nist.gov/vuln/detail/{threat['cve']}",
                "-" * 55
            ])

        lines.extend([
            "",
            "INTELLIGENCE NOTICE",
            "Catalog entries are not confirmed local infections.",
            "Verify affected products and installed versions.",
            "Cached information may be outdated.",
            "Human verification is required."
        ])

        return "\n".join(lines)


if __name__ == "__main__":

    engine = ThreatIntelligenceEngine()

    print("AEGIS GLOBAL THREAT INTELLIGENCE v0.8")
    print("Connecting to CISA threat database...")
    print()

    try:
        count = engine.update_cisa()
        print(f"Successfully retrieved {count} vulnerabilities.")

    except Exception as error:
        print(f"Online update failed: {error}")
        print("Displaying available cached intelligence.")

    print()
    print(engine.report())

    print()
    print("THREAT INTELLIGENCE ENGINE OPERATIONAL")
