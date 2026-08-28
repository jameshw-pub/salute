"""Deterministic, rule-based matching from alarm -> asset -> procedure.

No ML, no fuzzy-text scoring against alarm message content: that was tried
and dropped (see README "Assumptions / shortcuts taken" section) because
keyword-overlap against free-text alarm messages produced inconsistent
confidence scores even on the four sample alarms. Confidence here is instead
derived purely from *how* an identifier was resolved, which is deterministic
and easy to defend.
"""
from __future__ import annotations

import re
from typing import Optional


def normalize(value: str) -> str:
    """Uppercase, alphanumeric-only. Makes 'CRAH-450X-R2' and 'CRAH 450X R2'
    compare equal, and lets us do substring/prefix checks without punctuation
    getting in the way."""
    return re.sub(r"[^A-Z0-9]", "", value.upper())


def resolve_asset(alarm: dict, assets: list[dict]) -> dict:
    """Returns {"asset": asset|None, "method": str, "confidence": str}."""
    asset_id = alarm.get("asset_id")
    if asset_id:
        for asset in assets:
            if asset["asset_id"] == asset_id:
                return {"asset": asset, "method": "asset_id", "confidence": "high"}
        return {"asset": None, "method": "asset_id_not_found", "confidence": "none"}

    label = alarm.get("equipment_label")
    if label:
        norm_label = normalize(label)
        matches = [a for a in assets if normalize(a["model_number"]) in norm_label]
        if len(matches) == 1:
            return {"asset": matches[0], "method": "equipment_label", "confidence": "medium"}
        if len(matches) > 1:
            # Ambiguous: more than one known model number appears in the label.
            # Don't guess which one is right.
            return {"asset": None, "method": "equipment_label_ambiguous", "confidence": "none"}
        return {"asset": None, "method": "unresolved", "confidence": "none"}

    return {"asset": None, "method": "no_identifier", "confidence": "none"}


def resolve_procedure(asset: Optional[dict], mops: list[dict]) -> dict:
    """Returns {"procedure": mop|None, "method": str, "confidence": str,
    "candidates_considered": [mop_id, ...]}."""
    if asset is None:
        return {"procedure": None, "method": "asset_unresolved", "confidence": "none", "candidates_considered": []}

    norm_model = normalize(asset["model_number"])

    exact = [m for m in mops if normalize(m["applicable_model"]) == norm_model]
    if len(exact) > 1:
        # Ambiguous: more than one procedure claims the exact same applicable_model.
        # Don't guess which one is right.
        return {"procedure": None, "method": "ambiguous_exact_match", "confidence": "none", "candidates_considered": [m["mop_id"] for m in exact]}
    if exact:
        return {"procedure": exact[0], "method": "exact_model", "confidence": "high", "candidates_considered": [m["mop_id"] for m in exact]}

    # Family match: a procedure's applicable_model is a general family
    # ("CRAH-450X") and an asset's model_number is a specific unit within
    # that family ("CRAH-450X-R2"). Treat it as a family match when the
    # normalized applicable_model is a prefix of the normalized model number.
    family_matches = [m for m in mops if norm_model.startswith(normalize(m["applicable_model"]))]
    if family_matches:
        # Prefer the most specific (longest) applicable_model if more than one family fits.
        family_matches.sort(key=lambda m: len(m["applicable_model"]), reverse=True)
        best_len = len(family_matches[0]["applicable_model"])
        tied = [m for m in family_matches if len(m["applicable_model"]) == best_len]
        if len(tied) > 1:
            return {"procedure": None, "method": "ambiguous_family_match", "confidence": "none", "candidates_considered": [m["mop_id"] for m in tied]}
        return {"procedure": family_matches[0], "method": "model_family", "confidence": "high", "candidates_considered": [m["mop_id"] for m in family_matches]}

    return {"procedure": None, "method": "no_family_match", "confidence": "none", "candidates_considered": []}


def resolve_alarm(alarm: dict, assets: list[dict], mops: list[dict]) -> dict:
    asset_match = resolve_asset(alarm, assets)
    procedure_match = resolve_procedure(asset_match["asset"], mops)

    needs_review = asset_match["confidence"] != "high" or procedure_match["confidence"] != "high"

    return {
        "alarm_id": alarm["alarm_id"],
        "severity": alarm["severity"],
        "message": alarm["message"],
        "timestamp": alarm["timestamp"],
        "raw_asset_id": alarm.get("asset_id"),
        "equipment_label": alarm.get("equipment_label"),
        "asset": asset_match["asset"],
        "asset_match": {"method": asset_match["method"], "confidence": asset_match["confidence"]},
        "procedure": procedure_match["procedure"],
        "procedure_match": {
            "method": procedure_match["method"],
            "confidence": procedure_match["confidence"],
            "candidates_considered": procedure_match["candidates_considered"],
        },
        "needs_review": needs_review,
    }
