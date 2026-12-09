from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent

modules = sorted(base.glob("*.py"))
modules = [
    p for p in modules
    if p.name != "build_aegis.py"
]

command = [
    sys.executable,
    "-m",
    "PyInstaller",
    "--noconfirm",
    "--onedir",
    "--windowed",
    "--name",
    "AEGIS_Enterprise",
]

for module in modules:
    command.extend([
        "--add-data",
        f"{module};."
    ])
    command.extend([
        "--hidden-import",
        module.stem
    ])

command.append("aegis_launcher.py")

subprocess.run(command, cwd=base, check=True)

print("AEGIS packaging completed.")
