
import psutil
import socket
import time
from datetime import datetime
from collections import deque


class MonitorEngine:

    def __init__(self):
        self.history = deque(maxlen=60)
        self.events = deque(maxlen=200)
        self.active_alerts = set()
        self.last_network = psutil.net_io_counters()
        self.last_time = time.monotonic()
        psutil.cpu_percent(interval=None)

    def system_status(self):
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage(
            psutil.Process().cwd()
        )

        return {
            "hostname": socket.gethostname(),
            "cpu": psutil.cpu_percent(interval=None),
            "memory": memory.percent,
            "disk": disk.percent,
            "processes": len(psutil.pids()),
            "timestamp": datetime.now().isoformat(
                timespec="seconds"
            )
        }

    def network_activity(self):
        current = psutil.net_io_counters()
        now = time.monotonic()
        elapsed = max(now - self.last_time, 0.001)

        upload = max(
            0, current.bytes_sent -
            self.last_network.bytes_sent
        ) / elapsed / 1024

        download = max(
            0, current.bytes_recv -
            self.last_network.bytes_recv
        ) / elapsed / 1024

        self.last_network = current
        self.last_time = now

        return {
            "upload_kbps": round(upload, 2),
            "download_kbps": round(download, 2)
        }

    def process_list(self):
        results = []

        for process in psutil.process_iter(
            ["pid", "name", "memory_percent"]
        ):
            try:
                results.append(process.info)
            except (
                psutil.NoSuchProcess,
                psutil.AccessDenied
            ):
                continue

        return sorted(
            results,
            key=lambda item: (
                item.get("memory_percent") or 0
            ),
            reverse=True
        )

    def connections(self):
        results = []

        try:
            connections = psutil.net_connections(
                kind="inet"
            )
        except (psutil.AccessDenied, OSError) as error:
            return {
                "connections": [],
                "error": str(error)
            }

        for connection in connections:
            name = "Unknown"

            if connection.pid:
                try:
                    name = psutil.Process(
                        connection.pid
                    ).name()
                except (
                    psutil.NoSuchProcess,
                    psutil.AccessDenied
                ):
                    pass

            local = (
                f"{connection.laddr.ip}:"
                f"{connection.laddr.port}"
                if connection.laddr else "-"
            )

            remote = (
                f"{connection.raddr.ip}:"
                f"{connection.raddr.port}"
                if connection.raddr else "-"
            )

            results.append({
                "pid": connection.pid,
                "process": name,
                "local": local,
                "remote": remote,
                "status": connection.status
            })

        return {
            "connections": results,
            "error": None
        }

    def add_event(self, severity, message):
        self.events.appendleft({
            "time": datetime.now().strftime(
                "%H:%M:%S"
            ),
            "severity": severity,
            "message": message
        })

    def inspect_activity(self, status):
        checks = {
            "High CPU utilization": (
                status["cpu"] >= 90
            ),
            "High memory utilization": (
                status["memory"] >= 90
            ),
            "Low available disk space": (
                status["disk"] >= 95
            )
        }

        for message, active in checks.items():
            if active:
                if message not in self.active_alerts:
                    self.add_event("REVIEW", message)
                    self.active_alerts.add(message)
            else:
                self.active_alerts.discard(message)

    def snapshot(self):
        status = self.system_status()
        traffic = self.network_activity()

        data = {
            **status,
            **traffic
        }

        self.history.append(data)
        self.inspect_activity(status)

        return data

    def report(self):
        data = self.snapshot()
        network = self.connections()

        lines = [
            "AEGIS LIVE SECURITY MONITOR",
            "=" * 45,
            "",
            f"Endpoint: {data['hostname']}",
            f"Time: {data['timestamp']}",
            "",
            "SYSTEM ACTIVITY",
            f"CPU: {data['cpu']}%",
            f"Memory: {data['memory']}%",
            f"Disk: {data['disk']}%",
            f"Processes: {data['processes']}",
            "",
            "NETWORK ACTIVITY",
            f"Upload: {data['upload_kbps']} KB/s",
            f"Download: {data['download_kbps']} KB/s",
            "",
            "SECURITY REVIEW EVENTS"
        ]

        if self.events:
            for event in self.events:
                lines.append(
                    f"{event['time']} | "
                    f"{event['severity']} | "
                    f"{event['message']}"
                )
        else:
            lines.append(
                "No resource threshold alerts."
            )

        lines.extend([
            "",
            "TOP MEMORY PROCESSES"
        ])

        for process in self.process_list()[:10]:
            memory = process.get(
                "memory_percent"
            ) or 0

            lines.append(
                f"{process['name']} | "
                f"PID: {process['pid']} | "
                f"Memory: {memory:.2f}%"
            )

        lines.extend([
            "",
            "NETWORK CONNECTIONS"
        ])

        if network["error"]:
            lines.append(
                "Unavailable: " + network["error"]
            )
        else:
            lines.append(
                f"Total connections: "
                f"{len(network['connections'])}"
            )

            for connection in network[
                "connections"
            ][:15]:
                lines.append(
                    f"{connection['process']} | "
                    f"{connection['status']} | "
                    f"{connection['local']} -> "
                    f"{connection['remote']}"
                )

        lines.extend([
            "",
            "Monitoring engine operational.",
            "Resource alerts do not confirm malware."
        ])

        return "\n".join(lines)


if __name__ == "__main__":
    engine = MonitorEngine()
    time.sleep(1)
    print(engine.report())
