import os
import json
import ctypes
import subprocess
import ipaddress
from pathlib import Path
from datetime import datetime


class FirewallGuardian:

    def __init__(self):
        self.data_dir = (
            Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
            / "AEGIS" / "Firewall"
        )
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def is_admin(self):
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    def powershell(self, command):
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "$ErrorActionPreference='Stop'; " + command
            ],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=90
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip() or result.stdout.strip()
            )

        return result.stdout.strip()

    def json_query(self, command):
        output = self.powershell(
            command + " | ConvertTo-Json -Depth 5"
        )
        return json.loads(output) if output else []

    def profiles(self):
        return self.json_query(
            "Get-NetFirewallProfile -PolicyStore ActiveStore | "
            "Select-Object Name,Enabled,"
            "DefaultInboundAction,DefaultOutboundAction,"
            "LogAllowed,LogBlocked,LogFileName"
        )

    def services(self):
        return self.json_query(
            "Get-Service MpsSvc,BFE | "
            "Select-Object Name,DisplayName,"
            "@{Name='Status';Expression={$_.Status.ToString()}}"
        )

    def firewall_rules(self):
        return self.json_query(
            "Get-NetFirewallRule -PolicyStore ActiveStore | "
            "Where-Object {$_.Enabled -eq 'True' "
            "-and $_.Direction -eq 'Inbound' "
            "-and $_.Action -eq 'Allow'} | "
            "Select-Object DisplayName,Name,Profile,"
            "Direction,Action,PolicyStoreSource"
        )

    def connections(self):
        return self.json_query(
            "Get-NetTCPConnection -State Established | "
            "Select-Object LocalAddress,LocalPort,"
            "RemoteAddress,RemotePort,OwningProcess"
        )

    def security_events(self):
        return self.json_query(
            "$events = Get-WinEvent -FilterHashtable "
            "@{LogName='Security';"
            "Id=4946,4947,4948,4950,4954,4956,5025,5031,5152,5157;"
            "StartTime=(Get-Date).AddHours(-24)} "
            "-MaxEvents 100 -ErrorAction SilentlyContinue; "
            "$events | Select-Object Id,TimeCreated,Message"
        )

    def firewall_events(self):
        return self.json_query(
            "Get-WinEvent -LogName "
            "'Microsoft-Windows-Windows Firewall With Advanced Security/Firewall' "
            "-MaxEvents 50 | "
            "Select-Object Id,TimeCreated,Message"
        )

    def require_admin(self):
        if not self.is_admin():
            raise PermissionError(
                "Administrator permission is required."
            )

    def backup(self):
        self.require_admin()

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        filename = (
            self.data_dir / f"firewall_backup_{stamp}.wfw"
        )

        subprocess.run(
            [
                "netsh.exe",
                "advfirewall",
                "export",
                str(filename)
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=60
        )

        if not filename.is_file():
            raise RuntimeError("Firewall backup was not created.")

        return str(filename)

    def repair(self, approved=False):
        self.require_admin()

        if not approved:
            raise PermissionError(
                "Explicit repair approval is required."
            )

        backup_file = self.backup()

        self.powershell(
            "Set-NetFirewallProfile "
            "-Profile Domain,Private,Public "
            "-Enabled True"
        )

        return {
            "backup": backup_file,
            "profiles_after_repair": self.profiles()
        }

    def harden(self, approved=False):
        self.require_admin()

        if not approved:
            raise PermissionError(
                "Explicit hardening approval is required."
            )

        backup_file = self.backup()

        self.powershell(
            "Set-NetFirewallProfile "
            "-Profile Domain,Private,Public "
            "-Enabled True "
            "-DefaultInboundAction Block "
            "-DefaultOutboundAction Allow "
            "-LogBlocked True "
            "-LogMaxSizeKilobytes 16384"
        )

        return {
            "backup": backup_file,
            "profiles_after_hardening": self.profiles()
        }

    def block_ip(self, address, approved=False):
        self.require_admin()

        if not approved:
            raise PermissionError(
                "Explicit blocking approval is required."
            )

        address = str(ipaddress.ip_address(address))
        ip = ipaddress.ip_address(address)

        if not ip.is_global or "%" in address:
            raise ValueError(
                "Only verified public IP addresses are accepted."
            )

        backup_file = self.backup()

        self.powershell(
            f"New-NetFirewallRule "
            f"-DisplayName 'AEGIS Block {address}' "
            f"-Direction Inbound "
            f"-RemoteAddress '{address}' "
            f"-Action Block "
            f"-Profile Any"
        )

        return {
            "blocked_inbound": address,
            "backup": backup_file
        }

    def health_report(self):
        report = {
            "platform": "AEGIS Firewall Guardian",
            "timestamp": datetime.now().isoformat(),
            "administrator": self.is_admin(),
            "findings": [],
            "errors": []
        }

        checks = {
            "profiles": self.profiles,
            "services": self.services,
            "inbound_allow_rules": self.firewall_rules,
            "active_connections": self.connections,
            "security_events": self.security_events,
            "firewall_events": self.firewall_events
        }

        for name, function in checks.items():
            try:
                report[name] = function()
            except Exception as error:
                report[name] = None
                report["errors"].append(
                    f"{name}: {error}"
                )

        profiles = report.get("profiles") or []

        if isinstance(profiles, dict):
            profiles = [profiles]

        for profile in profiles:
            if profile.get("Enabled") in (False, 0, 2, "False"):
                report["findings"].append(
                    f"WARNING: {profile['Name']} firewall disabled."
                )

            if profile.get("DefaultInboundAction") in (2, "Allow"):
                report["findings"].append(
                    f"REVIEW: {profile['Name']} allows inbound traffic by default."
                )

        services = report.get("services") or []

        if isinstance(services, dict):
            services = [services]

        for service in services:
            if service.get("Status") != "Running":
                report["findings"].append(
                    f"WARNING: {service['Name']} is not running."
                )

        report["review_notice"] = (
            "Connections and firewall events are indicators "
            "for investigation, not proof of hacking. "
            "Missing events do not establish system safety."
        )

        return report

    def export_report(self):
        report = self.health_report()

        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        filename = (
            self.data_dir / f"firewall_report_{stamp}.json"
        )

        filename.write_text(
            json.dumps(report, indent=4, default=str),
            encoding="utf-8"
        )

        return str(filename)


def self_test():
    guardian = FirewallGuardian()

    print("=" * 50)
    print("AEGIS FIREWALL GUARDIAN v1.0")
    print("=" * 50)

    print("Administrator:", guardian.is_admin())
    print("Data directory:", guardian.data_dir)

    report = guardian.health_report()

    for name in (
        "profiles",
        "services",
        "inbound_allow_rules",
        "active_connections",
        "security_events",
        "firewall_events"
    ):
        status = (
            "PASSED"
            if report.get(name) is not None
            else "REVIEW REQUIRED"
        )

        print(f"{name}: {status}")

    print("\nSECURITY FINDINGS")

    for finding in report["findings"]:
        print(finding)

    if not report["findings"]:
        print("No profile or service warnings identified.")

    for error in report["errors"]:
        print("REVIEW:", error)

    print("\nFIREWALL GUARDIAN ENGINE INITIALIZED")
    print("No firewall settings were changed.")
    print("Administrator approval required for repairs.")
    print("Security events require human verification.")


if __name__ == "__main__":
    self_test()