"""Test on unseen patients (DS2): beat metrics, then patterns found from predicted beats."""
import json
from pathlib import Path

from app.automata import run_automata
from app.loader import DATA_DIR
from evaluation.evaluate import RHYTHM_FOR_PATTERN, compare_episodes, metrics
from ml.predict import predict_record
from ml.signal import CLASSES
from ml.splits import DS2

OUTPUT = Path(__file__).resolve().parent / "output" / "dl_report.json"


def evaluate(records=DS2) -> dict:
    confusion = [[0] * 5 for _ in range(5)]          # rows: truth, columns: predicted
    keys = ("tp", "fp", "fn", "groundTruthEpisodes")
    sources = ("annotationBeats", "predictedBeats")
    episodes = {s: {p: dict.fromkeys(keys, 0) for p in RHYTHM_FOR_PATTERN} for s in sources}

    for rec in records:
        data = json.loads((DATA_DIR / f"{rec}.json").read_text())
        predicted, _ = predict_record(rec)
        for truth, guess in zip(data["beats"], predicted):
            confusion[CLASSES.index(truth)][CLASSES.index(guess)] += 1
        for source, beats in zip(sources, (list(data["beats"]), list(predicted))):
            result, _ = run_automata(beats)
            for pattern, rhythm in RHYTHM_FOR_PATTERN.items():
                found = [d for d in result.detections if d.pattern == pattern]
                counts = compare_episodes(found, data.get("rhythmEpisodes", []), rhythm)
                for k in keys:
                    episodes[source][pattern][k] += counts[k]

    per_class = {}
    for i, name in enumerate(CLASSES):
        tp = confusion[i][i]
        support = sum(confusion[i])
        guessed = sum(row[i] for row in confusion)
        per_class[name] = {
            "support": support,
            "sensitivity": tp / support if support else None,
            "precision": tp / guessed if guessed else None,
            "f1": 2 * tp / (support + guessed) if support + guessed else None,
        }
    total = sum(map(sum, confusion))
    return {
        "testRecords": list(records),
        "beats": total,
        "accuracy": sum(confusion[i][i] for i in range(5)) / total,
        "perClass": per_class,
        "confusionMatrix": {"labels": CLASSES, "rows": confusion},
        "patternMetrics": {
            s: {p: metrics(c) for p, c in episodes[s].items()} for s in sources
        },
    }


if __name__ == "__main__":
    report = evaluate()
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in ("accuracy", "perClass", "patternMetrics")}, indent=2))
