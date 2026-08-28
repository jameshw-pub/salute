# Alarm to Procedure Lookup

## Run it

```
docker compose up --build
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/api/alarms (interactive docs at http://localhost:8000/docs)

## What I built

- **Backend (FastAPI/Python)**: loads `assets.json`, `alarms.json`, `mops.json` from disk at startup, resolves each alarm to an asset and a procedure once, and serves the enriched results.
  - `GET /api/alarms` — all alarms, enriched. Optional `?severity=critical|warning|info`.
  - `GET /api/alarms/{alarm_id}` — one alarm with full match detail.
- **Frontend (React + TypeScript)**: alarm list with severity filter, click an alarm to see its linked asset and procedure, with a confidence badge and a plain-language explanation of *how* each was resolved.
- **`app/matching.py`** is the whole matching engine — pure functions, no framework dependencies, unit tested directly (`backend/tests/test_matching.py`).

## Matching strategy

**Asset → Procedure (model family):** a procedure's `applicable_model` (e.g. `CRAH-450X`) is a family; an asset's `model_number` (e.g. `CRAH-450X-R2`) is a specific unit in that family. I normalize both (strip everything but letters/digits, uppercase) and check whether the normalized `applicable_model` is a *prefix* of the normalized `model_number`. That's enough to correctly match all three sample assets to their family MOP (`CRAH-450X-R2`→`CRAH-450X`, `PDU-220A`→`PDU-220`, `UPS-800T-v3`→`UPS-800`) without hardcoding any of them.

- Exact normalized match → `confidence: high`, method `exact_model`.
- Prefix/family match → `confidence: high`, method `model_family`.
- More than one family matches equally well → **no procedure returned**, method `ambiguous_family_match`, candidates listed instead of guessed.
- No family matches at all → **no procedure returned**, method `no_family_match`.

**Low-confidence / no-match handling:** the API never silently picks a fallback. When a procedure can't be resolved with confidence, `procedure` is `null` and `procedure_match.method`/`candidates_considered` explain why — the UI renders that as an explicit "no procedure matched" state with a reason, never a best-guess.

## Handling the gaps (alarms without a clean `asset_id`)

`AL-1002` has `asset_id: null` and only `equipment_label: "CRAH-450X R2 unit near rack 12"`. Resolution order:

1. If `asset_id` is present, look it up directly → `confidence: high`.
2. Otherwise, normalize `equipment_label` and check which known asset's normalized `model_number` appears inside it.
   - Exactly one match → resolved, but `confidence: medium` (it's an inference from free text, not a direct ID — the UI and API both surface this distinction so an operator knows it wasn't a certain match).
   - Zero or multiple matches → `asset: null`, flagged, not guessed.
3. Every alarm's overall `needs_review` flag is `true` whenever *either* the asset or the procedure confidence is anything less than `high` — that's how `AL-1002` ends up flagged in the UI even though both its asset and procedure did resolve.

## API and UI flow

List → filter by severity (pill buttons, including "all") → click a row → detail panel shows the asset (site, model, install date) and the matched procedure (id, title, family, summary), each with its own confidence badge and a one-line explanation of the resolution method. A "needs review" banner appears whenever anything in the chain was inferred rather than a direct match.

## Assumptions / shortcuts taken (60-90 min box)

- **No message-content matching.** I deliberately did *not* try to match the alarm's free-text `message` (e.g. "Battery self-test completed") against MOP titles/summaries to sanity-check relevance. `AL-1003` is assigned to `MOP-022` ("PDU Routine Inspection") purely because its asset (`A-205`, a PDU) is in the right model family — even though "battery self-test" reads like it belongs to a UPS, not a PDU. The matcher trusts `asset_id`/model-family linkage over alarm text. I did prototype a keyword-overlap score between the alarm message and each MOP's title/summary to catch exactly this kind of mismatch, but it didn't hold up: `AL-1004` ("Input voltage out of range" → UPS Battery **and Voltage** Fault Response) is the *cleanest* match in the dataset, yet the overlap ratio flagged it low-confidence too, since the alarm message is short and only "voltage" overlapped with the MOP's boilerplate-heavy text. A heuristic that mis-flags the obvious case isn't defensible in a system meant to avoid silent guessing, so I dropped it. **This is the first thing I'd revisit with more time** — see below.
- **In-memory, load-once dataset.** No database; the three JSON files are read at startup and resolved once. Fine for a fixed sample set, not for a live alarm stream — that would need incremental resolution and persistence.
- **No auth, no pagination.** Not asked for, dataset is tiny.
- **Frontend calls the backend directly on `localhost:8000`** rather than through a reverse proxy — simplest thing that works for a local single-command demo.

## What I'd do differently / add with more time

- Figure out a **non-fragile** way to weigh alarm-message relevance against model-family confidence (see below) — right now a family match wins even when the described fault clearly doesn't fit the procedure.
- Persist and version the matching decision (so re-running with updated MOPs doesn't silently change history for alarms already reviewed).
- Surface `needs_review` alarms as a dedicated queue/count in the UI rather than a per-row badge only.
- A couple more matcher edge-case tests (e.g. two assets whose model numbers both appear in one label).

## Testing

```
cd backend
pip install -r requirements.txt
python -m pytest tests/ -v
```

9 tests covering: direct `asset_id` resolution, `equipment_label` fallback resolution, unresolvable/no-identifier cases, exact vs. family procedure matching, the "don't guess" no-match path, and two full-pipeline checks (a clean high-confidence alarm and a flagged low-confidence one).
