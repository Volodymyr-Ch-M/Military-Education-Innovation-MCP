import os
from pathlib import Path
import subprocess
import sys
import venv

root = Path(__file__).resolve().parent
if sys.version_info[:2] != (3, 12):
    sys.exit("Use Python 3.12")
venv.create(root / ".venv", with_pip=True)
python = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
subprocess.run([python, "-m", "pip", "install", "-r", "requirements.txt"], cwd=root, check=True)
subprocess.run([python, "probe.py"], cwd=root, check=True)
