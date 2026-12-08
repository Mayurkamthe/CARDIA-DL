from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from app.automata import (
    M1_TRANSITIONS,
    M2_TRANSITIONS,
    M3_TRANSITIONS,
    normalize_beats,
    regex_verify_bursts,
    run_automata,
)


def test_all_90_transitions_match_proposal_tables():
    symbols = ("N", "V", "S", "F", "Q")
    expected_m1_rows = {
        "q0": [("q0", "none"), ("q1", "none"), ("q0", "none"), ("q0", "none"), ("q0", "none")],
        "q1": [("q0", "SINGLE_PVC"), ("q2", "none"), ("q0", "SINGLE_PVC"), ("q0", "SINGLE_PVC"), ("q0", "SINGLE_PVC")],
        "q2": [("q0", "COUPLET"), ("q3", "none"), ("q0", "COUPLET"), ("q0", "COUPLET"), ("q0", "COUPLET")],
        "q3": [("q0", "RUN"), ("q3", "none"), ("q0", "RUN"), ("q0", "RUN"), ("q0", "RUN")],
    }
    expected_m2_rows = {
        "b0": ["b0", "b1", "b0", "b0", "b0"],
        "b1": ["b2", "b1", "b0", "b0", "b0"],
        "b2": ["b0", "b3", "b0", "b0", "b0"],
        "b3": ["b4", "b1", "b0", "b0", "b0"],
        "b4": ["b0", "b5", "b0", "b0", "b0"],
        "b5": ["b4", "b1", "b0", "b0", "b0"],
    }
    expected_m3_rows = {
        "t0": ["t0", "t1", "t0", "t0", "t0"],
        "t1": ["t2", "t1", "t0", "t0", "t0"],
        "t2": ["t3", "t1", "t0", "t0", "t0"],
        "t3": ["t0", "t4", "t0", "t0", "t0"],
        "t4": ["t5", "t1", "t0", "t0", "t0"],
        "t5": ["t6", "t1", "t0", "t0", "t0"],
        "t6": ["t0", "t7", "t0", "t0", "t0"],
        "t7": ["t5", "t1", "t0", "t0", "t0"],
    }

    expected_m1 = {
        (state, symbol): output
        for state, row in expected_m1_rows.items()
        for symbol, output in zip(symbols, row)
    }
    expected_m2 = {
        (state, symbol): target
        for state, row in expected_m2_rows.items()
        for symbol, target in zip(symbols, row)
    }
    expected_m3 = {
        (state, symbol): target
        for state, row in expected_m3_rows.items()
        for symbol, target in zip(symbols, row)
    }

    assert len(expected_m1) + len(expected_m2) + len(expected_m3) == 90
    assert M1_TRANSITIONS == expected_m1
    assert M2_TRANSITIONS == expected_m2
    assert M3_TRANSITIONS == expected_m3


def test_proposal_sequences():
    # Single PVC
    res, _ = run_automata(normalize_beats("NNVN"))
    assert res.counts["SINGLE_PVC"] == 1

    # Couplet
    res, _ = run_automata(normalize_beats("NVVN"))
    assert res.counts["COUPLET"] == 1

    # Run of 4
    res, _ = run_automata(normalize_beats("NVVVVN"))
    assert res.counts["RUN"] == 1
    assert res.detections[0].length == 4

    # Bigeminy accepted
    res, trace = run_automata(normalize_beats("NVNVNV"))
    assert res.counts["BIGEMINY"] == 1
    assert [s.m2.state for s in trace.steps[:6]] == ["b0", "b1", "b2", "b3", "b4", "b5"]

    # Trigeminy accepted
    res, trace = run_automata(normalize_beats("NVNNVNNV"))
    assert res.counts["TRIGEMINY"] == 1
    assert [s.m3.state for s in trace.steps[:8]] == ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "t7"]

    # Interrupted bigeminy
    res, _ = run_automata(normalize_beats("VNSVNV"))
    assert res.counts["BIGEMINY"] == 0

    # End-of-record couplet flush
    res, trace = run_automata(normalize_beats("NVV"))
    assert res.counts["COUPLET"] == 1
    assert trace.steps[-1].symbol == "END"
    assert trace.steps[-1].m1.output == "COUPLET"


def test_matches_frontend_mock_exactly():
    mock_seq = "NNVVNNNVNVNVNN"
    res, trace = run_automata(normalize_beats(mock_seq))

    assert res.beatCount == 14
    assert res.counts == {
        "SINGLE_PVC": 3,
        "COUPLET": 1,
        "RUN": 0,
        "BIGEMINY": 1,
        "TRIGEMINY": 0,
    }
    assert [d.to_contract_dict() for d in res.detections] == [
        {"pattern": "COUPLET", "beatNumber": 3, "endBeat": 4, "time": None},
        {"pattern": "SINGLE_PVC", "beatNumber": 8, "endBeat": 8, "time": None},
        {"pattern": "BIGEMINY", "beatNumber": 8, "endBeat": 12, "time": None},
        {"pattern": "SINGLE_PVC", "beatNumber": 10, "endBeat": 10, "time": None},
        {"pattern": "SINGLE_PVC", "beatNumber": 12, "endBeat": 12, "time": None},
    ]
    assert len(trace.steps) == 15
    assert trace.steps[4].m1.model_dump() == {"state": "q0", "output": "COUPLET"}
    assert trace.steps[11].m2.model_dump() == {"state": "b5", "accepted": True}
    assert trace.steps[-1].model_dump() == {
        "beat": 15,
        "symbol": "END",
        "m1": {"state": "q0", "output": "none"},
        "m2": {"state": "b0", "accepted": False},
        "m3": {"state": "t3", "accepted": False},
    }
    assert regex_verify_bursts(mock_seq) == {
        "SINGLE_PVC": 3,
        "COUPLET": 1,
        "RUN": 0,
    }
