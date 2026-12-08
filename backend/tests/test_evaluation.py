from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.append(str(Path(__file__).resolve().parent.parent))
from evaluation.evaluate import compare_episodes, linear_fit


def test_episode_overlap_matching_is_one_to_one():
    predictions = [
        SimpleNamespace(beatNumber=10, endBeat=14),
        SimpleNamespace(beatNumber=12, endBeat=16),
        SimpleNamespace(beatNumber=30, endBeat=34),
    ]
    episodes = [
        {"rhythm": "(VT", "startBeat": 11, "endBeat": 15},
        {"rhythm": "(VT", "startBeat": 40, "endBeat": 45},
        {"rhythm": "(B", "startBeat": 30, "endBeat": 35},
    ]

    assert compare_episodes(predictions, episodes, "(VT") == {
        "tp": 1,
        "fp": 2,
        "fn": 1,
        "groundTruthEpisodes": 2,
    }


def test_runtime_fit_reports_linear_relationship():
    fit = linear_fit([100, 200, 300], [1.0, 2.0, 3.0])

    assert abs(fit["slopeMsPerBeat"] - 0.01) < 1e-12
    assert abs(fit["interceptMs"]) < 1e-12
    assert fit["rSquared"] == 1.0
