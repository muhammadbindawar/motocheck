"""
storage.py
----------
Saves everything in one small JSON file on the phone (works offline).

On a phone, Flet gives us a private app folder through the
FLET_APP_STORAGE_DATA environment variable. On a PC (while testing in
VS Code) we fall back to a ".motocheck" folder in your home directory,
so your data and API key never end up inside the GitHub project folder.
"""

import json
import os
from pathlib import Path

DEFAULT_MODEL = "gemini-3.5-flash-lite"

DEFAULT_DATA = {
    "bike": {"name": "", "reg_no": ""},
    "inspections": [],          # newest first
    "settings": {"api_key": "", "model": DEFAULT_MODEL, "language": "English"},
}


def get_data_dir():
    folder = os.getenv("FLET_APP_STORAGE_DATA")
    if folder:
        path = Path(folder)
    else:
        path = Path.home() / ".motocheck"
    path.mkdir(parents=True, exist_ok=True)
    return path


class Store:
    def __init__(self, file_path=None):
        self.file_path = Path(file_path) if file_path else get_data_dir() / "motocheck_data.json"
        self.data = self._load()

    # ---------- load / save ----------
    def _load(self):
        data = json.loads(json.dumps(DEFAULT_DATA))  # deep copy of defaults
        if self.file_path.exists():
            try:
                saved = json.loads(self.file_path.read_text(encoding="utf-8"))
                data["bike"].update(saved.get("bike", {}))
                data["settings"].update(saved.get("settings", {}))
                data["inspections"] = saved.get("inspections", [])
            except (json.JSONDecodeError, OSError):
                pass  # broken file -> start fresh instead of crashing
        return data

    def save(self):
        self.file_path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    # ---------- helpers ----------
    @property
    def bike(self):
        return self.data["bike"]

    @property
    def settings(self):
        return self.data["settings"]

    @property
    def inspections(self):
        return self.data["inspections"]

    def add_inspection(self, record):
        self.inspections.insert(0, record)
        self.save()

    def delete_inspection(self, index):
        if 0 <= index < len(self.inspections):
            self.inspections.pop(index)
            self.save()

    def last_inspection(self):
        return self.inspections[0] if self.inspections else None
