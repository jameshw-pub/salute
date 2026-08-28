import json
import pathlib
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .matching import resolve_alarm
from .models import EnrichedAlarm

DATA_DIR = pathlib.Path(__file__).parent / "data"


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text())


app = FastAPI(title="Alarm to Procedure Lookup")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

assets = load_json("assets.json")
alarms = load_json("alarms.json")
mops = load_json("mops.json")

# Small, static dataset: resolve everything once at startup instead of
# re-running the matcher on every request.
enriched_alarms = [resolve_alarm(alarm, assets, mops) for alarm in alarms]
enriched_by_id = {a["alarm_id"]: a for a in enriched_alarms}


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/alarms", response_model=List[EnrichedAlarm])
def list_alarms(severity: Optional[str] = Query(default=None)):
    if severity:
        return [a for a in enriched_alarms if a["severity"] == severity]
    return enriched_alarms


@app.get("/api/alarms/{alarm_id}", response_model=EnrichedAlarm)
def get_alarm(alarm_id: str):
    alarm = enriched_by_id.get(alarm_id)
    if alarm is None:
        raise HTTPException(status_code=404, detail=f"alarm '{alarm_id}' not found")
    return alarm
