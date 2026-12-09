import sys
import runpy
from pathlib import Path

BASE = Path(__file__).resolve().parent

def main():
    target = "aegis_enterprise.py"

    if len(sys.argv) > 1:
        target = Path(sys.argv[1]).name

    path = BASE / target

    if path.suffix != ".py" or not path.is_file():
        raise FileNotFoundError(f"Module not found: {target}")

    sys.argv = [str(path)] + sys.argv[2:]
    runpy.run_path(str(path), run_name="__main__")

if __name__ == "__main__":
    main()