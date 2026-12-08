import json
from pathlib import Path
from typing import List, Optional, Tuple
from .automata import normalize_beats
from .models import Req, Sym

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# 44 non-paced MIT-BIH Arrhythmia Database records (excludes 102, 104, 107, 217)
MITBIH_RECORDS = [
    "100", "101", "103", "105", "106", "108", "109", "111", "112", "113",
    "114", "115", "116", "117", "118", "119", "121", "122", "123", "124",
    "200", "201", "202", "203", "205", "207", "208", "209", "210", "212",
    "213", "214", "215", "219", "220", "221", "222", "223", "228", "230",
    "231", "232", "233", "234",
]

PACED_RECORDS = {"102", "104", "107", "217"}


def list_available_records() -> List[str]:
    prepared = sorted(p.stem for p in DATA_DIR.glob("*.json") if p.stem in MITBIH_RECORDS)
    return prepared if prepared else MITBIH_RECORDS


def resolve_input(req: Req) -> Tuple[List[Sym], Optional[List[int]]]:
    if req.source == "model" and (not req.record or (req.beats or "").strip()):
        raise ValueError("source 'model' needs a record, not typed beats.")

    if req.beats is not None and req.beats.strip() != "":
        beats = normalize_beats(req.beats)
        start = req.start or 0
        end = start + req.count if req.count is not None else len(beats)
        sliced = beats[start:end]
        if not sliced:
            raise ValueError("Selected beat slice is empty.")
        return sliced, None

    if req.record:
        rec_id = req.record.strip()
        if rec_id in PACED_RECORDS:
            raise ValueError(f"Record {rec_id} is a paced record and is excluded from CARDIA.")
        if rec_id not in MITBIH_RECORDS:
            raise ValueError(f"Unknown MIT-BIH record '{rec_id}'.")

        rec_file = DATA_DIR / f"{rec_id}.json"
        if not rec_file.exists():
            raise FileNotFoundError(
                f"Record {rec_id} not prepared yet. Run: python data_prep/prepare_mitbih.py"
            )

        payload = json.loads(rec_file.read_text(encoding="utf-8"))
        beats = normalize_beats(payload["beats"])
        samples: List[int] = payload.get("samples", [])

        if req.source == "model":
            from ml.predict import predict_record
            beats = list(predict_record(rec_id)[0])

        start = req.start or 0
        end = start + req.count if req.count is not None else len(beats)
        sliced_beats = beats[start:end]
        sliced_samples = samples[start:end] if samples else None
        if not sliced_beats:
            raise ValueError("Selected record window contains no beats.")
        return sliced_beats, sliced_samples

    raise ValueError("Provide either 'beats' or 'record' in the request body.")