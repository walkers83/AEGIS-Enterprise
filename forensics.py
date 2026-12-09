from contextlib import closing
import os
import sqlite3
import hashlib
import uuid
import json
from pathlib import Path
from datetime import datetime, timezone


class ForensicsEngine:

    def __init__(self, data_dir=None):
        self.data_dir = Path(data_dir or (
            Path(os.getenv("LOCALAPPDATA", str(Path.home())))
            / "AEGIS" / "Forensics"
        ))

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.evidence_dir = self.data_dir / "Evidence"
        self.evidence_dir.mkdir(exist_ok=True)

        self.db_path = self.data_dir / "forensics.db"
        self.initialize_database()

    def now(self):
        return datetime.now(timezone.utc).isoformat()

    def connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize_database(self):
        with closing(self.connect()) as db, db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS cases (
                    case_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    investigator TEXT NOT NULL,
                    description TEXT,
                    created TEXT,
                    status TEXT
                );

                CREATE TABLE IF NOT EXISTS evidence (
                    evidence_id TEXT PRIMARY KEY,
                    case_id TEXT NOT NULL REFERENCES cases(case_id),
                    filename TEXT,
                    original_path TEXT,
                    stored_path TEXT,
                    size INTEGER,
                    md5 TEXT,
                    sha1 TEXT,
                    sha256 TEXT,
                    modified TEXT,
                    collected TEXT
                );

                CREATE TABLE IF NOT EXISTS custody (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id TEXT REFERENCES cases(case_id),
                    evidence_id TEXT REFERENCES evidence(evidence_id),
                    action TEXT,
                    investigator TEXT,
                    timestamp TEXT,
                    notes TEXT
                );
            """)

    def create_case(self, title, investigator, description=""):
        if not title.strip() or not investigator.strip():
            raise ValueError("Title and investigator are required.")

        case_id = "AEG-" + uuid.uuid4().hex[:12].upper()

        with closing(self.connect()) as db, db:
            db.execute("""
                INSERT INTO cases VALUES (?, ?, ?, ?, ?, ?)
            """, (
                case_id,
                title,
                investigator,
                description,
                self.now(),
                "OPEN"
            ))

        return case_id

    def list_cases(self):
        with closing(self.connect()) as db, db:
            return [
                dict(row) for row in db.execute(
                    "SELECT * FROM cases ORDER BY created DESC"
                )
            ]

    def calculate_hashes(self, file_path):
        md5 = hashlib.md5(usedforsecurity=False)
        sha1 = hashlib.sha1(usedforsecurity=False)
        sha256 = hashlib.sha256()

        with open(file_path, "rb") as file:
            while chunk := file.read(1024 * 1024):
                md5.update(chunk)
                sha1.update(chunk)
                sha256.update(chunk)

        return {
            "md5": md5.hexdigest(),
            "sha1": sha1.hexdigest(),
            "sha256": sha256.hexdigest()
        }

    def add_evidence(self, case_id, file_path, investigator):
        source = Path(file_path).resolve()

        if not source.is_file():
            raise FileNotFoundError(source)

        if not investigator.strip():
            raise ValueError("Investigator is required.")

        with closing(self.connect()) as db, db:
            case = db.execute(
                "SELECT * FROM cases WHERE case_id = ?",
                (case_id,)
            ).fetchone()

        if case is None:
            raise ValueError("Case not found.")

        evidence_id = uuid.uuid4().hex.upper()
        destination = self.evidence_dir / evidence_id

        before = source.stat()
        original_hashes = self.calculate_hashes(source)

        try:
            with source.open("rb") as incoming:
                with destination.open("xb") as outgoing:
                    while chunk := incoming.read(1024 * 1024):
                        outgoing.write(chunk)

            copied_hashes = self.calculate_hashes(destination)
            after = source.stat()

            if (
                original_hashes != copied_hashes
                or before.st_size != after.st_size
                or before.st_mtime_ns != after.st_mtime_ns
            ):
                raise ValueError("Source changed or copy verification failed.")

            modified = datetime.fromtimestamp(
                before.st_mtime, timezone.utc
            ).isoformat()

            with closing(self.connect()) as db, db:
                db.execute("""
                    INSERT INTO evidence
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    evidence_id,
                    case_id,
                    source.name,
                    str(source),
                    str(destination),
                    before.st_size,
                    copied_hashes["md5"],
                    copied_hashes["sha1"],
                    copied_hashes["sha256"],
                    modified,
                    self.now()
                ))

                db.execute("""
                    INSERT INTO custody
                    (case_id, evidence_id, action,
                     investigator, timestamp, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    case_id,
                    evidence_id,
                    "EVIDENCE COLLECTED",
                    investigator,
                    self.now(),
                    "File copied and hashes verified."
                ))

        except Exception:
            destination.unlink(missing_ok=True)
            raise

        return evidence_id

    def list_evidence(self, case_id):
        with closing(self.connect()) as db, db:
            return [
                dict(row) for row in db.execute("""
                    SELECT * FROM evidence
                    WHERE case_id = ?
                    ORDER BY collected DESC
                """, (case_id,))
            ]

    def verify_evidence(self, evidence_id, investigator):
        with closing(self.connect()) as db, db:
            row = db.execute("""
                SELECT * FROM evidence WHERE evidence_id = ?
            """, (evidence_id,)).fetchone()

        if row is None:
            raise ValueError("Evidence not found.")

        try:
            hashes = self.calculate_hashes(row["stored_path"])

            verified = all(
                hashes[key] == row[key]
                for key in ("md5", "sha1", "sha256")
            )

            result = "VERIFIED" if verified else "HASH MISMATCH"

        except OSError as error:
            result = f"UNAVAILABLE: {error}"

        self.record_custody(
            row["case_id"],
            evidence_id,
            "INTEGRITY CHECK",
            investigator,
            result
        )

        return result

    def record_custody(
        self, case_id, evidence_id,
        action, investigator, notes=""
    ):
        if not investigator.strip():
            raise ValueError("Investigator is required.")

        with closing(self.connect()) as db, db:
            row = db.execute("""
                SELECT case_id FROM evidence
                WHERE evidence_id = ?
            """, (evidence_id,)).fetchone()

            if row is None or row["case_id"] != case_id:
                raise ValueError("Evidence does not belong to case.")

            db.execute("""
                INSERT INTO custody
                (case_id, evidence_id, action,
                 investigator, timestamp, notes)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                case_id,
                evidence_id,
                action,
                investigator,
                self.now(),
                notes
            ))

    def chain_of_custody(self, case_id):
        with closing(self.connect()) as db, db:
            return [
                dict(row) for row in db.execute("""
                    SELECT * FROM custody
                    WHERE case_id = ?
                    ORDER BY id
                """, (case_id,))
            ]

    def search_evidence(self, case_id, keyword):
        keyword = keyword.lower()

        return [
            item for item in self.list_evidence(case_id)
            if any(
                keyword in str(value).lower()
                for value in item.values()
            )
        ]

    def timeline(self, case_id):
        events = []

        for item in self.list_evidence(case_id):
            events.append({
                "timestamp": item["modified"],
                "event": "SOURCE FILE MODIFIED",
                "file": item["filename"]
            })

            events.append({
                "timestamp": item["collected"],
                "event": "EVIDENCE COLLECTED",
                "file": item["filename"]
            })

        return sorted(events, key=lambda item: item["timestamp"])

    def report(self, case_id):
        with closing(self.connect()) as db, db:
            case = db.execute("""
                SELECT * FROM cases WHERE case_id = ?
            """, (case_id,)).fetchone()

        if case is None:
            raise ValueError("Case not found.")

        report = {
            "report": "AEGIS DIGITAL FORENSICS REPORT",
            "generated": self.now(),
            "case": dict(case),
            "evidence": self.list_evidence(case_id),
            "chain_of_custody": self.chain_of_custody(case_id),
            "timeline": self.timeline(case_id),
            "notice": (
                "Human verification required. "
                "Hashes verify file consistency, "
                "not authenticity or malicious intent."
            )
        }

        return json.dumps(report, indent=4)

    def export_report(self, case_id, destination):
        content = self.report(case_id)

        with open(destination, "x", encoding="utf-8") as file:
            file.write(content)

        return str(destination)


if __name__ == "__main__":
    import tempfile

    engine = ForensicsEngine()

    print("=" * 60)
    print("AEGIS DIGITAL FORENSICS ENGINE v0.9")
    print("=" * 60)
    print("Database:", engine.db_path)
    print("Evidence storage:", engine.evidence_dir)
    print("Existing cases:", len(engine.list_cases()))

    print("\nRunning isolated forensic self-test...")

    with tempfile.TemporaryDirectory() as folder:
        test_engine = ForensicsEngine(Path(folder) / "Test")
        sample = Path(folder) / "sample.txt"
        sample.write_text("AEGIS forensic test", encoding="utf-8")

        case_id = test_engine.create_case(
            "Self-test", "AEGIS Test Investigator"
        )

        evidence_id = test_engine.add_evidence(
            case_id, sample, "AEGIS Test Investigator"
        )

        result = test_engine.verify_evidence(
            evidence_id, "AEGIS Test Investigator"
        )

        if result != "VERIFIED":
            raise RuntimeError(result)

        print("Case management: PASSED")
        print("Evidence collection: PASSED")
        print("File hashing: PASSED")
        print("Integrity verification: PASSED")
        print("Custody records:", len(
            test_engine.chain_of_custody(case_id)
        ))

    print("\nFORENSICS ENGINE OPERATIONAL")
    print("Use only authorized evidence.")
    print("Professional forensic validation is required.")
