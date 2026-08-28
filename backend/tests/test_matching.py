import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from app.matching import resolve_alarm, resolve_asset, resolve_procedure

ASSETS = [
    {"asset_id": "A-204", "site": "DC-East-3", "model_number": "CRAH-450X-R2", "install_date": "2022-03-14"},
    {"asset_id": "A-205", "site": "DC-East-3", "model_number": "PDU-220A", "install_date": "2021-11-02"},
    {"asset_id": "A-206", "site": "DC-East-3", "model_number": "UPS-800T-v3", "install_date": "2020-07-19"},
]

MOPS = [
    {"mop_id": "MOP-014", "title": "CRAH High Discharge Temp Response", "applicable_model": "CRAH-450X", "summary": "..."},
    {"mop_id": "MOP-022", "title": "PDU Routine Inspection", "applicable_model": "PDU-220", "summary": "..."},
    {"mop_id": "MOP-031", "title": "UPS Battery and Voltage Fault Response", "applicable_model": "UPS-800", "summary": "..."},
]


def test_asset_id_resolves_directly():
    alarm = {"asset_id": "A-204"}
    result = resolve_asset(alarm, ASSETS)
    assert result["asset"]["asset_id"] == "A-204"
    assert result["method"] == "asset_id"
    assert result["confidence"] == "high"


def test_equipment_label_resolves_when_asset_id_missing():
    alarm = {"asset_id": None, "equipment_label": "CRAH-450X R2 unit near rack 12"}
    result = resolve_asset(alarm, ASSETS)
    assert result["asset"]["asset_id"] == "A-204"
    assert result["method"] == "equipment_label"
    assert result["confidence"] == "medium"


def test_unresolvable_alarm_returns_none_not_a_guess():
    alarm = {"asset_id": None, "equipment_label": "some unrelated device"}
    result = resolve_asset(alarm, ASSETS)
    assert result["asset"] is None
    assert result["method"] == "unresolved"
    assert result["confidence"] == "none"


def test_no_identifier_at_all():
    alarm = {"asset_id": None}
    result = resolve_asset(alarm, ASSETS)
    assert result["asset"] is None
    assert result["method"] == "no_identifier"


def test_procedure_family_match_despite_revision_suffix():
    asset = ASSETS[0]  # CRAH-450X-R2
    result = resolve_procedure(asset, MOPS)
    assert result["procedure"]["mop_id"] == "MOP-014"
    assert result["method"] == "model_family"
    assert result["confidence"] == "high"


def test_procedure_no_match_does_not_guess():
    asset = {"asset_id": "A-999", "site": "DC-East-3", "model_number": "CHILLER-100", "install_date": "2024-01-01"}
    result = resolve_procedure(asset, MOPS)
    assert result["procedure"] is None
    assert result["method"] == "no_family_match"
    assert result["confidence"] == "none"


def test_procedure_unresolved_when_asset_unresolved():
    result = resolve_procedure(None, MOPS)
    assert result["procedure"] is None
    assert result["method"] == "asset_unresolved"


def test_procedure_exact_match_tie_does_not_guess():
    asset = {"asset_id": "A-999", "site": "DC-East-3", "model_number": "CRAH-450X", "install_date": "2024-01-01"}
    duplicate_mops = MOPS + [
        {"mop_id": "MOP-014B", "title": "CRAH High Discharge Temp Response (rev B)", "applicable_model": "CRAH-450X", "summary": "..."},
    ]
    result = resolve_procedure(asset, duplicate_mops)
    assert result["procedure"] is None
    assert result["method"] == "ambiguous_exact_match"
    assert set(result["candidates_considered"]) == {"MOP-014", "MOP-014B"}


def test_full_pipeline_flags_low_confidence_alarm_for_review():
    alarm = {
        "alarm_id": "AL-1002",
        "asset_id": None,
        "equipment_label": "CRAH-450X R2 unit near rack 12",
        "severity": "warning",
        "message": "Filter differential pressure high",
        "timestamp": "2026-07-10T04:02:00Z",
    }
    result = resolve_alarm(alarm, ASSETS, MOPS)
    assert result["asset"]["asset_id"] == "A-204"
    assert result["procedure"]["mop_id"] == "MOP-014"
    assert result["needs_review"] is True  # asset confidence is "medium", not "high"


def test_full_pipeline_high_confidence_alarm_not_flagged():
    alarm = {
        "alarm_id": "AL-1001",
        "asset_id": "A-204",
        "severity": "critical",
        "message": "High discharge air temperature",
        "timestamp": "2026-07-10T03:12:00Z",
    }
    result = resolve_alarm(alarm, ASSETS, MOPS)
    assert result["needs_review"] is False
