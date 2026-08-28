export type Confidence = "high" | "medium" | "none";

export interface AssetInfo {
  asset_id: string;
  site: string;
  model_number: string;
  install_date: string;
}

export interface AssetMatch {
  method: string;
  confidence: Confidence;
}

export interface ProcedureInfo {
  mop_id: string;
  title: string;
  applicable_model: string;
  summary: string;
}

export interface ProcedureMatch {
  method: string;
  confidence: Confidence;
  candidates_considered: string[];
}

export interface EnrichedAlarm {
  alarm_id: string;
  severity: string;
  message: string;
  timestamp: string;
  raw_asset_id: string | null;
  equipment_label: string | null;
  asset: AssetInfo | null;
  asset_match: AssetMatch;
  procedure: ProcedureInfo | null;
  procedure_match: ProcedureMatch;
  needs_review: boolean;
}
