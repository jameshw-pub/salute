import type { EnrichedAlarm } from "../types";

const ASSET_METHOD_LABEL: Record<string, string> = {
  asset_id: "Resolved directly from the alarm's asset_id.",
  equipment_label: "No asset_id on this alarm — inferred from the free-text equipment_label instead.",
  equipment_label_ambiguous: "More than one known asset model appears in the equipment_label; not resolved.",
  unresolved: "No asset_id and the equipment_label didn't match any known asset model.",
  no_identifier: "This alarm has neither an asset_id nor an equipment_label.",
  asset_id_not_found: "This alarm's asset_id doesn't match any known asset.",
};

const PROCEDURE_METHOD_LABEL: Record<string, string> = {
  exact_model: "The asset's model number exactly matches a procedure's applicable_model.",
  model_family: "The asset's model number belongs to this procedure's general model family.",
  ambiguous_family_match: "More than one procedure family matched this asset's model number equally well.",
  no_family_match: "No procedure's applicable_model family matches this asset's model number.",
  asset_unresolved: "No procedure was looked up because the asset itself couldn't be resolved.",
};

function ConfidenceBadge({ confidence }: { confidence: string }) {
  return <span className={`badge badge-confidence-${confidence}`}>{confidence} confidence</span>;
}

export function AlarmDetail({ alarm }: { alarm: EnrichedAlarm }) {
  return (
    <div className="alarm-detail">
      <h2>{alarm.alarm_id}</h2>
      <p className="detail-message">{alarm.message}</p>
      <p className="detail-timestamp">{new Date(alarm.timestamp).toUTCString()}</p>

      {alarm.needs_review && (
        <div className="review-banner">
          ⚠ This match needs human review — see the notes below before acting on it.
        </div>
      )}

      <section className="detail-section">
        <h3>Asset</h3>
        <ConfidenceBadge confidence={alarm.asset_match.confidence} />
        <p className="method-note">{ASSET_METHOD_LABEL[alarm.asset_match.method] ?? alarm.asset_match.method}</p>
        {alarm.asset ? (
          <dl>
            <dt>Asset ID</dt>
            <dd>{alarm.asset.asset_id}</dd>
            <dt>Site</dt>
            <dd>{alarm.asset.site}</dd>
            <dt>Model number</dt>
            <dd>{alarm.asset.model_number}</dd>
            <dt>Installed</dt>
            <dd>{alarm.asset.install_date}</dd>
          </dl>
        ) : (
          <p className="no-match">No asset resolved.</p>
        )}
        {alarm.equipment_label && (
          <p className="raw-field">equipment_label: "{alarm.equipment_label}"</p>
        )}
      </section>

      <section className="detail-section">
        <h3>Procedure</h3>
        <ConfidenceBadge confidence={alarm.procedure_match.confidence} />
        <p className="method-note">
          {PROCEDURE_METHOD_LABEL[alarm.procedure_match.method] ?? alarm.procedure_match.method}
        </p>
        {alarm.procedure ? (
          <dl>
            <dt>MOP ID</dt>
            <dd>{alarm.procedure.mop_id}</dd>
            <dt>Title</dt>
            <dd>{alarm.procedure.title}</dd>
            <dt>Applicable model</dt>
            <dd>{alarm.procedure.applicable_model}</dd>
            <dt>Summary</dt>
            <dd>{alarm.procedure.summary}</dd>
          </dl>
        ) : (
          <p className="no-match">
            No procedure matched with confidence.
            {alarm.procedure_match.candidates_considered.length > 0 && (
              <> Ambiguous candidates: {alarm.procedure_match.candidates_considered.join(", ")}.</>
            )}
          </p>
        )}
      </section>
    </div>
  );
}
