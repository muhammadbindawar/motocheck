"""
Simple tests for the app logic (no phone or UI needed).
Run from the project folder with:   pytest
"""

from ai_mechanic import build_prompt, get_advice, offline_advice
from checklist_data import CHECKLIST, ITEMS_BY_ID
from inspection import (
    build_record,
    compute_verdict,
    count_checked,
    list_faults,
    new_results,
    unchecked_items,
)
from storage import Store


def all_ok():
    results = new_results()
    for r in results.values():
        r["status"] = "ok"
    return results


def test_checklist_ids_are_unique():
    ids = [item["id"] for item in CHECKLIST]
    assert len(ids) == len(set(ids))


def test_every_item_has_valid_severity():
    for item in CHECKLIST:
        assert item["severity"] in ("critical", "major", "minor")


def test_new_inspection_is_empty():
    results = new_results()
    assert count_checked(results) == 0
    assert len(unchecked_items(results)) == len(CHECKLIST)


def test_all_ok_is_safe():
    record = build_record(all_ok(), "12000")
    assert record["verdict"] == "safe"
    assert record["faults"] == []


def test_critical_fault_means_do_not_ride():
    results = all_ok()
    results["front_brake"] = {"status": "fault", "note": "lever very soft"}
    results["horn"] = {"status": "fault", "note": ""}
    faults = list_faults(results)
    assert faults[0]["id"] == "front_brake"          # most serious first
    assert compute_verdict(faults) == "unsafe"


def test_major_fault_means_caution():
    results = all_ok()
    results["chain"]["status"] = "fault"
    assert compute_verdict(list_faults(results)) == "caution"


def test_minor_fault_only():
    results = all_ok()
    results["mirrors"]["status"] = "fault"
    assert compute_verdict(list_faults(results)) == "safe_minor"


def test_na_is_not_a_fault():
    results = all_ok()
    results["brake_fluid"]["status"] = "na"
    assert compute_verdict(list_faults(results)) == "safe"


def test_store_saves_and_loads(tmp_path):
    file = tmp_path / "data.json"
    store = Store(file)
    store.bike["name"] = "Honda CD70"
    store.add_inspection(build_record(all_ok(), "500"))
    again = Store(file)
    assert again.bike["name"] == "Honda CD70"
    assert len(again.inspections) == 1


def test_offline_advice_understands_roman_urdu():
    text = offline_advice("bike se dhuan aa raha hai aur awaz bhi", [])
    assert "Smoke" in text and "noise" in text.lower()


def test_offline_advice_uses_fault_tips():
    faults = [{"id": "chain", "title": "Chain tension and oiling",
               "severity": "major", "note": "very loose"}]
    text = offline_advice("", faults)
    assert ITEMS_BY_ID["chain"]["tip"] in text
    assert "very loose" in text


def test_prompt_contains_faults_and_language():
    faults = [{"id": "front_brake", "title": "Front brake", "severity": "critical", "note": ""}]
    prompt = build_prompt("brake weak", faults, "CD70", "Roman Urdu")
    assert "Front brake" in prompt and "Roman Urdu" in prompt and "CD70" in prompt


def test_no_api_key_falls_back_to_offline():
    text, source = get_advice("bike start nahi ho rahi", [], "", {"api_key": ""})
    assert source == "offline"
    assert "not starting" in text
