import argparse
import csv
import json
import matplotlib
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Iterable, List

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.append(str(Path(__file__).resolve().parent.parent))
from app.automata import normalize_beats, regex_verify_bursts, run_automata
from app.loader import DATA_DIR, MITBIH_RECORDS

RHYTHM_FOR_PATTERN = {
    "BIGEMINY": "(B",
    "TRIGEMINY": "(T",
    "RUN": "(VT",
}
TIMING_REPEATS = 7


def overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return max(a_start, b_start) <= min(a_end, b_end)


def compare_episodes(predictions: Iterable[object], episodes: List[dict], rhythm: str) -> dict:
    expected = sorted(
        (episode for episode in episodes if episode.get("rhythm") == rhythm),
        key=lambda episode: (episode["startBeat"], episode["endBeat"]),
    )
    unmatched = set(range(len(expected)))
    tp = fp = 0

    for pred in sorted(predictions, key=lambda item: (item.beatNumber, item.endBeat)):
        match = next(
            (
                index
                for index in sorted(unmatched)
                if overlaps(
                    pred.beatNumber,
                    pred.endBeat,
                    expected[index]["startBeat"],
                    expected[index]["endBeat"],
                )
            ),
            None,
        )
        if match is None:
            fp += 1
        else:
            tp += 1
            unmatched.remove(match)

    return {"tp": tp, "fp": fp, "fn": len(unmatched), "groundTruthEpisodes": len(expected)}


def metrics(counts: dict) -> dict:
    tp, fp, fn = counts["tp"], counts["fp"], counts["fn"]
    return {
        **counts,
        "sensitivity": tp / (tp + fn) if tp + fn else None,
        "precision": tp / (tp + fp) if tp + fp else None,
    }


def linear_fit(xs: List[int], ys: List[float]) -> dict:
    if len(xs) < 2:
        return {"slopeMsPerBeat": None, "interceptMs": None, "rSquared": None}
    mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
    ss_x = sum((x - mean_x) ** 2 for x in xs)
    if ss_x == 0:
        return {"slopeMsPerBeat": None, "interceptMs": None, "rSquared": None}
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / ss_x
    intercept = mean_y - slope * mean_x
    ss_total = sum((y - mean_y) ** 2 for y in ys)
    ss_error = sum((y - (slope * x + intercept)) ** 2 for x, y in zip(xs, ys))
    return {
        "slopeMsPerBeat": slope,
        "interceptMs": intercept,
        "rSquared": 1 - ss_error / ss_total if ss_total else 1.0,
    }


def evaluate(data_dir: Path, output_dir: Path) -> dict:
    missing = [record for record in MITBIH_RECORDS if not (data_dir / f"{record}.json").exists()]
    if missing:
        raise SystemExit(f"Missing prepared MIT-BIH records: {', '.join(missing)}")

    output_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    sizes: List[int] = []
    timings: List[float] = []
    total_beats = regex_mismatches = 0
    annotation_records = 0
    annotation_labels = set()
    aggregate = {
        pattern: {"tp": 0, "fp": 0, "fn": 0, "groundTruthEpisodes": 0}
        for pattern in RHYTHM_FOR_PATTERN
    }
    mismatch_details = []

    for record in MITBIH_RECORDS:
        data = json.loads((data_dir / f"{record}.json").read_text(encoding="utf-8"))
        sequence = data["beats"]
        beats = normalize_beats(sequence)
        result, _ = run_automata(beats, data.get("samples"))
        repeated_timings = []
        for _ in range(TIMING_REPEATS):
            started = time.perf_counter()
            run_automata(beats, data.get("samples"))
            repeated_timings.append((time.perf_counter() - started) * 1000)
        elapsed_ms = median(repeated_timings)

        expected_bursts = regex_verify_bursts(sequence)
        row = {
            "record": record,
            "beatCount": len(beats),
            "runtimeMs": elapsed_ms,
            "regexMismatches": 0,
            "rhythmAnnotationsAvailable": bool(data.get("rhythmAnnotationsAvailable")),
        }
        for pattern in ("SINGLE_PVC", "COUPLET", "RUN"):
            actual, expected = result.counts[pattern], expected_bursts[pattern]
            if actual != expected:
                row["regexMismatches"] += 1
                mismatch_details.append({
                    "record": record,
                    "pattern": pattern,
                    "actual": actual,
                    "expected": expected,
                })

        annotations = data.get("rhythmEpisodes", [])
        if row["rhythmAnnotationsAvailable"]:
            annotation_records += 1
            annotation_labels.update(ep.get("rhythm") for ep in annotations)
            for pattern, rhythm in RHYTHM_FOR_PATTERN.items():
                predictions = [det for det in result.detections if det.pattern == pattern]
                class_counts = compare_episodes(predictions, annotations, rhythm)
                for key in ("tp", "fp", "fn", "groundTruthEpisodes"):
                    aggregate[pattern][key] += class_counts[key]
                    row[f"{pattern}_{key}"] = class_counts[key]
        else:
            for pattern in RHYTHM_FOR_PATTERN:
                for key in ("tp", "fp", "fn", "groundTruthEpisodes"):
                    row[f"{pattern}_{key}"] = None

        regex_mismatches += row["regexMismatches"]
        total_beats += len(beats)
        sizes.append(len(beats))
        timings.append(elapsed_ms)
        rows.append(row)

    all_annotations_available = annotation_records == len(MITBIH_RECORDS)
    runtime_fit = linear_fit(sizes, timings)
    report = {
        "generatedAtUtc": datetime.now(timezone.utc).isoformat(),
        "recordsExpected": len(MITBIH_RECORDS),
        "recordsEvaluated": len(rows),
        "totalBeats": total_beats,
        "regexVerification": {
            "checkedPatterns": ["SINGLE_PVC", "COUPLET", "RUN"],
            "mismatches": regex_mismatches,
            "status": "passed" if regex_mismatches == 0 else "failed",
            "details": mismatch_details,
        },
        "rhythmAnnotationCoverage": {
            "recordsWithAnnotationsChecked": annotation_records,
            "recordsExpected": len(MITBIH_RECORDS),
            "labelsFound": sorted(label for label in annotation_labels if label),
            "status": "complete" if all_annotations_available else "incomplete",
            "note": None if all_annotations_available else (
                "Regenerate records with data_prep.prepare_mitbih; rhythm metrics are withheld "
                "until every record has rhythmAnnotationsAvailable=true."
            ),
        },
        "rhythmEpisodeMetrics": {
            pattern: metrics(aggregate[pattern]) if all_annotations_available else None
            for pattern in RHYTHM_FOR_PATTERN
        },
        "runtime": {
            "unit": "milliseconds",
            "repetitionsPerRecord": TIMING_REPEATS,
            "minimumMs": min(timings),
            "maximumMs": max(timings),
            "meanMs": sum(timings) / len(timings),
            "linearFit": runtime_fit,
        },
    }

    (output_dir / "evaluation_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    with (output_dir / "evaluation_records.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    plt.figure(figsize=(8, 4.5))
    plt.scatter(sizes, timings, color="#2563eb", alpha=0.8, label="MIT-BIH records")
    if runtime_fit["slopeMsPerBeat"] is not None:
        x0, x1 = min(sizes), max(sizes)
        y0 = runtime_fit["slopeMsPerBeat"] * x0 + runtime_fit["interceptMs"]
        y1 = runtime_fit["slopeMsPerBeat"] * x1 + runtime_fit["interceptMs"]
        plt.plot([x0, x1], [y0, y1], color="#dc2626", label="Linear fit")
    plt.title("CARDIA Runtime vs. MIT-BIH Record Length")
    plt.xlabel("Number of beats")
    plt.ylabel("Execution time (ms)")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "runtime_plot.png", dpi=150)
    plt.close()
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate CARDIA against prepared MIT-BIH records.")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "output")
    args = parser.parse_args()
    report = evaluate(args.data_dir, args.output_dir)

    print(f"Records evaluated: {report['recordsEvaluated']}/{report['recordsExpected']}")
    print(f"Total beats: {report['totalBeats']}")
    print(f"Regex mismatches: {report['regexVerification']['mismatches']}")
    coverage = report["rhythmAnnotationCoverage"]
    print(f"Rhythm annotation coverage: {coverage['recordsWithAnnotationsChecked']}/{coverage['recordsExpected']}")
    if coverage["status"] == "complete":
        for pattern, values in report["rhythmEpisodeMetrics"].items():
            print(
                f"{pattern}: sensitivity={values['sensitivity']}, precision={values['precision']} "
                f"(TP={values['tp']}, FP={values['fp']}, FN={values['fn']})"
            )
    else:
        print("Rhythm sensitivity/precision not computed: annotation coverage is incomplete.")
    print(f"Runtime linear fit R²: {report['runtime']['linearFit']['rSquared']}")
    print(f"Saved report, CSV, and plot to {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
