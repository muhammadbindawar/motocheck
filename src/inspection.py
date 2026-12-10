"""
inspection.py
-------------
The "brain" of the checklist. No UI code here, so it is easy to test.

An inspection is stored as a simple dict:
{
    "date": "2026-12-10 08:30",
    "odometer": "15230",
    "results": {"front_brake": {"status": "ok", "note": ""}, ...},
    "verdict": "unsafe" | "caution" | "safe_minor" | "safe",
    "faults": [ {"id": ..., "title": ..., "severity": ..., "note": ...}, ... ]
}
"""

from datetime import datetime

from checklist_data import CHECKLIST, ITEMS_BY_ID

STATUS_OK = "ok"
STATUS_FAULT = "fault"
STATUS_NA = "na"

# What each verdict means for the rider
VERDICTS = {
    "unsafe": {
        "title": "NOT SAFE - Do not ride",
        "message": "A critical fault was found. Get it fixed before riding.",
        "color": "red",
    },
    "caution": {
        "title": "Ride with caution",
        "message": "Major faults found. Ride slowly and get them fixed soon.",
        "color": "orange",
    },
    "safe_minor": {
        "title": "Safe to ride (minor issues)",
        "message": "Only small issues found. Fix them when you can.",
        "color": "amber",
    },
    "safe": {
        "title": "Safe to ride",
        "message": "Everything looks good. Have a safe ride!",
        "color": "green",
    },
}


def new_results():
    """Empty results for a fresh inspection (nothing checked yet)."""
    return {item["id"]: {"status": None, "note": ""} for item in CHECKLIST}


def count_checked(results):
    """How many items already have an answer (OK / Fault / N/A)."""
    return sum(1 for r in results.values() if r["status"] is not None)


def unchecked_items(results):
    """Titles of items the rider has not answered yet."""
    return [ITEMS_BY_ID[item_id]["title"]
            for item_id, r in results.items() if r["status"] is None]


def list_faults(results):
    """Return every item marked as Fault, most serious first."""
    order = {"critical": 0, "major": 1, "minor": 2}
    faults = []
    for item_id, r in results.items():
        if r["status"] == STATUS_FAULT:
            item = ITEMS_BY_ID[item_id]
            faults.append({
                "id": item_id,
                "title": item["title"],
                "category": item["category"],
                "severity": item["severity"],
                "note": r.get("note", "").strip(),
            })
    faults.sort(key=lambda f: order[f["severity"]])
    return faults


def compute_verdict(faults):
    """
    Decide if the bike is safe to ride.
      - any critical fault  -> unsafe
      - any major fault     -> caution
      - only minor faults   -> safe_minor
      - no faults           -> safe
    """
    severities = {f["severity"] for f in faults}
    if "critical" in severities:
        return "unsafe"
    if "major" in severities:
        return "caution"
    if "minor" in severities:
        return "safe_minor"
    return "safe"


def build_record(results, odometer=""):
    """Turn the finished checklist into a record we can save in history."""
    faults = list_faults(results)
    return {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "odometer": str(odometer).strip(),
        "results": results,
        "faults": faults,
        "verdict": compute_verdict(faults),
    }
