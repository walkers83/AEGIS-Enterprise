
import sqlite3
import subprocess
import json
import time
import os
from pathlib import Path
from datetime import datetime


class GuardianEngine:

    def __init__(self):
        folder = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
        folder = folder / "AEGIS"
        folder.mkdir(parents=True, exist_ok=True)
        self.database = folder / "guardian.db"
        self.initialize_database()

    def initialize_database(self):
        with sqlite3.connect(self.database) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS security_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    source TEXT,
                    severity TEXT,
                    event_id INTEGER,
                    record_id INTEGER,
                    message TEXT,
                    UNIQUE(source, record_id, timestamp)
                )
            """)

    def save_event(self, timestamp, source, severity,
                   event_id, record_id, message):

        with sqlite3.connect(self.database) as db:
            cursor = db.execute("""
                INSERT OR IGNORE INTO security_events
                (timestamp, source, severity, event_id,
                 record_id, message)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                timestamp, source, severity,
                event_id, record_id, message
            ))
            return cursor.rowcount == 1

    def powershell(self, command):
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip() or "Query failed"
            )

        output = result.stdout.strip()

        if not output:
            return []

        data = json.loads(output)

        if isinstance(data, dict):
            return [data]

        return data or []

    def classify_event(self, event_id):
        levels = {
            1116: "HIGH",
            1117: "MEDIUM",
            1118: "HIGH",
            1119: "HIGH",
            5001: "HIGH",
            5007: "REVIEW",
            4625: "REVIEW",
            1102: "HIGH",
            4719: "REVIEW"
        }

        return levels.get(event_id, "INFO")

    def collect_events(self, source, event_ids):
        ids = ",".join(str(int(i)) for i in event_ids)

        command = (
            "[Console]::OutputEncoding = "
            "[System.Text.Encoding]::UTF8; "
            "$ErrorActionPreference = 'Stop'; "
            "try { "
            "$events = Get-WinEvent -FilterHashtable "
            "@{LogName='" + source + "'; "
            "Id=@(" + ids + "); "
            "StartTime=(Get-Date).AddHours(-24)} "
            "-MaxEvents 200 -ErrorAction Stop; "
            "$events | Select-Object Id,RecordId,"
            "@{Name='Timestamp';Expression="
            "{$_.TimeCreated.ToString('o')}},"
            "Message | ConvertTo-Json -Depth 3 "
            "} catch { "
            "if ($_.FullyQualifiedErrorId -like "
            "'NoMatchingEventsFound*') { '[]' } "
            "else { throw } }"
        )

        events = self.powershell(command)
        added = 0

        for event in events:
            event_id = int(event.get("Id", 0))
            record_id = int(event.get("RecordId", 0))
            timestamp = event.get("Timestamp", "")
            severity = self.classify_event(event_id)
            message = event.get("Message") or "No details"

            if self.save_event(
                timestamp,
                source,
                severity,
                event_id,
                record_id,
                message
            ):
                added += 1
                print(
                    f"[{severity}] Event {event_id}",
                    flush=True
                )

        return added

    def inspect_defender(self):
        return self.collect_events(
            "Microsoft-Windows-Windows Defender/Operational",
            [1116, 1117, 1118, 1119, 5001, 5007]
        )

    def inspect_security(self):
        return self.collect_events(
            "Security",
            [4625, 1102, 4719]
        )

    def scan(self):
        results = {}

        checks = {
            "Microsoft Defender": self.inspect_defender,
            "Windows Security": self.inspect_security
        }

        for name, check in checks.items():
            try:
                results[name] = (
                    f"{check()} new events recorded"
                )
            except Exception as error:
                results[name] = f"UNAVAILABLE: {error}"

        return results

    def history(self, limit=20):
        with sqlite3.connect(self.database) as db:
            return db.execute("""
                SELECT timestamp, source, severity,
                       event_id, message
                FROM security_events
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,)).fetchall()

    def report(self):
        results = self.scan()

        lines = [
            "AEGIS GUARDIAN SECURITY REPORT",
            "=" * 45,
            "",
            f"Generated: {datetime.now()}",
            f"Database: {self.database}",
            "",
            "SECURITY EVENT COLLECTION"
        ]

        for name, result in results.items():
            lines.append(f"{name}: {result}")

        lines.extend(["", "RECENT SECURITY EVENTS", ""])

        events = self.history()

        if not events:
            lines.append("No stored events.")

        for timestamp, source, severity, event_id, message in events:
            lines.extend([
                f"[{severity}] Event ID: {event_id}",
                f"Time: {timestamp}",
                f"Source: {source}",
                message[:500],
                ""
            ])

        lines.extend([
            "GUARDIAN ENGINE OPERATIONAL",
            "Events require human verification.",
            "Unavailable checks do not indicate safety.",
            "Guardian does not replace antivirus protection."
        ])

        return "\n".join(lines)

    def monitor(self, interval=30):
        print("AEGIS Guardian monitoring active.")
        print("Press Ctrl+C to stop.")

        try:
            while True:
                results = self.scan()

                for name, result in results.items():
                    print(f"{name}: {result}")

                time.sleep(interval)

        except KeyboardInterrupt:
            print("\nGuardian monitoring stopped.")


if __name__ == "__main__":
    import sys

    engine = GuardianEngine()

    if "--monitor" in sys.argv:
        engine.monitor()
    else:
        print(engine.report())
