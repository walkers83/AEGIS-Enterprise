import subprocess
import json
import os
import ctypes
from datetime import datetime


class DefenseEngine:

    def is_admin(self):
        try:
            return bool(
                ctypes.windll.shell32.IsUserAnAdmin()
            )
        except Exception:
            return False

    def powershell(self, command, timeout=60):
        try:
            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    "$ErrorActionPreference='Stop'; "
                    + command
                ],
                capture_output=True,
                text=True,
                errors="replace",
                timeout=timeout,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            return {
                "success": result.returncode == 0,
                "output": result.stdout.strip(),
                "error": result.stderr.strip()
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": "",
                "error": (
                    "Operation timed out. "
                    "Its final status is unknown."
                )
            }

        except Exception as error:
            return {
                "success": False,
                "output": "",
                "error": str(error)
            }

    def read_json(self, command):
        result = self.powershell(
            command + " | ConvertTo-Json -Depth 5"
        )

        if not result["success"]:
            return {
                "error": result["error"]
                or "Security query failed."
            }

        try:
            return json.loads(result["output"])
        except (ValueError, TypeError):
            return {
                "error": "No readable security data returned."
            }

    def firewall_status(self):
        return self.read_json(
            "Get-NetFirewallProfile | "
            "Select-Object Name,"
            "@{Name='Enabled';Expression={"
            "if ($_.Enabled.ToString() -eq 'True') {$true} "
            "elseif ($_.Enabled.ToString() -eq 'False') {$false} "
            "else {$null}}},"
            "DefaultInboundAction,"
            "DefaultOutboundAction"
        )

    def antivirus_status(self):
        return self.read_json(
            "Get-MpComputerStatus | "
            "Select-Object AntivirusEnabled,"
            "RealTimeProtectionEnabled,"
            "BehaviorMonitorEnabled,"
            "IoavProtectionEnabled,"
            "AntivirusSignatureLastUpdated,"
            "QuickScanEndTime,"
            "FullScanEndTime,"
            "AMRunningMode"
        )

    def antivirus_providers(self):
        return self.powershell(
            "Get-CimInstance "
            "-Namespace root/SecurityCenter2 "
            "-ClassName AntivirusProduct | "
            "Select-Object displayName | Format-Table"
        )

    def threat_history(self):
        return self.powershell(
            "Get-MpThreatDetection | "
            "Select-Object -First 50 | Format-List"
        )

    def quick_scan(self):
        return self.powershell(
            "Start-MpScan -ScanType QuickScan",
            timeout=3600
        )

    def full_scan(self):
        return self.powershell(
            "Start-MpScan -ScanType FullScan",
            timeout=86400
        )

    def update_definitions(self):
        return self.powershell(
            "Update-MpSignature",
            timeout=600
        )

    def open_windows_security(self):
        try:
            os.startfile("windowsdefender:")
            return {
                "success": True,
                "output": "Windows Security opened."
            }
        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }

    def assessment(self):
        firewall = self.firewall_status()
        antivirus = self.antivirus_status()

        findings = []

        if isinstance(firewall, dict):
            if "error" in firewall:
                findings.append(
                    "UNKNOWN: Firewall status unavailable."
                )
                profiles = []
            else:
                profiles = [firewall]

        elif isinstance(firewall, list):
            profiles = firewall

        else:
            profiles = []

        for profile in profiles:
            name = profile.get("Name", "Unknown")
            enabled = profile.get("Enabled")

            if enabled is True:
                findings.append(
                    f"PASS: {name} firewall enabled."
                )
            elif enabled is False:
                findings.append(
                    f"WARNING: {name} firewall disabled."
                )
            else:
                findings.append(
                    f"UNKNOWN: {name} firewall status."
                )

        if not profiles:
            findings.append(
                "REVIEW: Firewall coverage not confirmed."
            )

        if (
            not isinstance(antivirus, dict)
            or "error" in antivirus
        ):
            findings.append(
                "UNKNOWN: Defender status unavailable."
            )
        else:
            checks = {
                "AntivirusEnabled":
                    "Defender antivirus",
                "RealTimeProtectionEnabled":
                    "Defender real-time protection",
                "BehaviorMonitorEnabled":
                    "Behavior monitoring",
                "IoavProtectionEnabled":
                    "Downloaded file protection"
            }

            for key, label in checks.items():
                value = antivirus.get(key)

                if value is True:
                    findings.append(
                        f"PASS: {label} enabled."
                    )
                elif value is False:
                    findings.append(
                        f"REVIEW: {label} disabled."
                    )
                else:
                    findings.append(
                        f"UNKNOWN: {label} status."
                    )

        warnings = sum(
            item.startswith(("WARNING:", "REVIEW:"))
            for item in findings
        )

        unknown = sum(
            item.startswith("UNKNOWN:")
            for item in findings
        )

        return {
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            ),
            "administrator": self.is_admin(),
            "firewall": firewall,
            "antivirus": antivirus,
            "findings": findings,
            "warnings": warnings,
            "unknown": unknown
        }

    def report(self):
        data = self.assessment()

        lines = [
            "AEGIS ACTIVE DEFENSE ENGINE",
            "=" * 45,
            "",
            f"Assessment: {data['timestamp']}",
            f"Administrator: {data['administrator']}",
            f"Review items: {data['warnings']}",
            f"Unknown checks: {data['unknown']}",
            "",
            "SECURITY FINDINGS",
            ""
        ]

        lines.extend(data["findings"])

        lines.extend([
            "",
            "RECOMMENDATIONS",
            "",
            "Review disabled security controls.",
            "Confirm the active antivirus provider.",
            "Keep security definitions updated.",
            "Follow organizational security policies.",
            "",
            "This assessment checks selected controls.",
            "It does not guarantee a threat-free system."
        ])

        return "\n".join(lines)


if __name__ == "__main__":
    engine = DefenseEngine()
    print(engine.report())
