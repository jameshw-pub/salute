from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class AssetInfo(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    asset_id: str
    site: str
    model_number: str
    install_date: str


class AssetMatch(BaseModel):
    method: str
    confidence: str


class ProcedureInfo(BaseModel):
    mop_id: str
    title: str
    applicable_model: str
    summary: str


class ProcedureMatch(BaseModel):
    method: str
    confidence: str
    candidates_considered: List[str] = []


class EnrichedAlarm(BaseModel):
    alarm_id: str
    severity: str
    message: str
    timestamp: str
    raw_asset_id: Optional[str] = None
    equipment_label: Optional[str] = None
    asset: Optional[AssetInfo] = None
    asset_match: AssetMatch
    procedure: Optional[ProcedureInfo] = None
    procedure_match: ProcedureMatch
    needs_review: bool
