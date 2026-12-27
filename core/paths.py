import os
import sys
from pathlib import Path


def resource(path):
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return root / path


def data_path():
    return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "HANDPLAY" / "handplay.sqlite3"
