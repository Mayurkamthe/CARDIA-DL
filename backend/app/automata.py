import re
from typing import Dict, List, Optional, Tuple
from .models import (
    Detection,
    DetectResponse,
    DFAStep,
    M1Step,
    Pattern,
    Sym,
    TraceResponse,
    TraceStep,
)

ALPHABET = {"N", "S", "V", "F", "Q"}

# Table 3: M1 Mealy Machine (state, input) -> (next_state, output)
M1_TRANSITIONS: Dict[Tuple[str, str], Tuple[str, str]] = {
    ("q0", "N"): ("q0", "none"),
    ("q0", "V"): ("q1", "none"),
    ("q0", "S"): ("q0", "none"),
    ("q0", "F"): ("q0", "none"),
    ("q0", "Q"): ("q0", "none"),
    ("q1", "N"): ("q0", "SINGLE_PVC"),
    ("q1", "V"): ("q2", "none"),
    ("q1", "S"): ("q0", "SINGLE_PVC"),
    ("q1", "F"): ("q0", "SINGLE_PVC"),
    ("q1", "Q"): ("q0", "SINGLE_PVC"),
    ("q2", "N"): ("q0", "COUPLET"),
    ("q2", "V"): ("q3", "none"),
    ("q2", "S"): ("q0", "COUPLET"),
    ("q2", "F"): ("q0", "COUPLET"),
    ("q2", "Q"): ("q0", "COUPLET"),
    ("q3", "N"): ("q0", "RUN"),
    ("q3", "V"): ("q3", "none"),
    ("q3", "S"): ("q0", "RUN"),
    ("q3", "F"): ("q0", "RUN"),
    ("q3", "Q"): ("q0", "RUN"),
}

# Table 4: M2 Bigeminy DFA (state, input) -> next_state (Accepting: b5)
M2_TRANSITIONS: Dict[Tuple[str, str], str] = {
    ("b0", "N"): "b0", ("b0", "V"): "b1", ("b0", "S"): "b0", ("b0", "F"): "b0", ("b0", "Q"): "b0",
    ("b1", "N"): "b2", ("b1", "V"): "b1", ("b1", "S"): "b0", ("b1", "F"): "b0", ("b1", "Q"): "b0",
    ("b2", "N"): "b0", ("b2", "V"): "b3", ("b2", "S"): "b0", ("b2", "F"): "b0", ("b2", "Q"): "b0",
    ("b3", "N"): "b4", ("b3", "V"): "b1", ("b3", "S"): "b0", ("b3", "F"): "b0", ("b3", "Q"): "b0",
    ("b4", "N"): "b0", ("b4", "V"): "b5", ("b4", "S"): "b0", ("b4", "F"): "b0", ("b4", "Q"): "b0",
    ("b5", "N"): "b4", ("b5", "V"): "b1", ("b5", "S"): "b0", ("b5", "F"): "b0", ("b5", "Q"): "b0",
}

# Table 5: M3 Trigeminy DFA (state, input) -> next_state (Accepting: t7)
M3_TRANSITIONS: Dict[Tuple[str, str], str] = {
    ("t0", "N"): "t0", ("t0", "V"): "t1", ("t0", "S"): "t0", ("t0", "F"): "t0", ("t0", "Q"): "t0",
    ("t1", "N"): "t2", ("t1", "V"): "t1", ("t1", "S"): "t0", ("t1", "F"): "t0", ("t1", "Q"): "t0",
    ("t2", "N"): "t3", ("t2", "V"): "t1", ("t2", "S"): "t0", ("t2", "F"): "t0", ("t2", "Q"): "t0",
    ("t3", "N"): "t0", ("t3", "V"): "t4", ("t3", "S"): "t0", ("t3", "F"): "t0", ("t3", "Q"): "t0",
    ("t4", "N"): "t5", ("t4", "V"): "t1", ("t4", "S"): "t0", ("t4", "F"): "t0", ("t4", "Q"): "t0",
    ("t5", "N"): "t6", ("t5", "V"): "t1", ("t5", "S"): "t0", ("t5", "F"): "t0", ("t5", "Q"): "t0",
    ("t6", "N"): "t0", ("t6", "V"): "t7", ("t6", "S"): "t0", ("t6", "F"): "t0", ("t6", "Q"): "t0",
    ("t7", "N"): "t5", ("t7", "V"): "t1", ("t7", "S"): "t0", ("t7", "F"): "t0", ("t7", "Q"): "t0",
}


def normalize_beats(raw: str) -> List[Sym]:
    cleaned = "".join(raw.upper().split())
    if not cleaned:
        raise ValueError("Beat sequence cannot be empty.")
    invalid = sorted({ch for ch in cleaned if ch not in ALPHABET})
    if invalid:
        raise ValueError(f"Invalid beat symbol(s): {', '.join(invalid)}. Allowed: N, S, V, F, Q.")
    return list(cleaned)  # type: ignore[return-value]


def _beat_time(samples: Optional[List[int]], beat_num_1based: int, fs: float = 360.0) -> Optional[float]:
    if not samples or beat_num_1based < 1 or beat_num_1based > len(samples):
        return None
    return round(samples[beat_num_1based - 1] / fs, 3)


def run_automata(
    beats: List[Sym],
    samples: Optional[List[int]] = None,
) -> Tuple[DetectResponse, TraceResponse]:
    m1_state = "q0"
    v_start: Optional[int] = None
    v_count = 0

    m2_state = "b0"
    m2_start: Optional[int] = None
    m2_last_accept: Optional[int] = None

    m3_state = "t0"
    m3_start: Optional[int] = None
    m3_last_accept: Optional[int] = None

    detections: List[Detection] = []
    steps: List[TraceStep] = []

    for idx, sym in enumerate(beats, start=1):
        # --- M1 (Mealy + counter) ---
        next_m1, m1_out = M1_TRANSITIONS[(m1_state, sym)]
        if sym == "V":
            if v_count == 0:
                v_start = idx
            v_count += 1
        else:
            if m1_out != "none" and v_start is not None:
                detections.append(
                    Detection(
                        pattern=m1_out,  # type: ignore[arg-type]
                        beatNumber=v_start,
                        endBeat=idx - 1,
                        time=_beat_time(samples, v_start),
                        length=v_count if m1_out == "RUN" else None,
                    )
                )
            v_start = None
            v_count = 0
        m1_state = next_m1

        # --- M2 (Bigeminy DFA) ---
        prev_m2 = m2_state
        m2_state = M2_TRANSITIONS[(prev_m2, sym)]
        if m2_state == "b1":
            if m2_last_accept is not None and m2_start is not None:
                detections.append(
                    Detection(
                        pattern="BIGEMINY",
                        beatNumber=m2_start,
                        endBeat=m2_last_accept,
                        time=_beat_time(samples, m2_start),
                    )
                )
            m2_start = idx
            m2_last_accept = None
        elif m2_state == "b5":
            m2_last_accept = idx
        elif m2_state == "b0":
            if m2_last_accept is not None and m2_start is not None:
                detections.append(
                    Detection(
                        pattern="BIGEMINY",
                        beatNumber=m2_start,
                        endBeat=m2_last_accept,
                        time=_beat_time(samples, m2_start),
                    )
                )
            m2_start = None
            m2_last_accept = None

        # --- M3 (Trigeminy DFA) ---
        prev_m3 = m3_state
        m3_state = M3_TRANSITIONS[(prev_m3, sym)]
        if m3_state == "t1":
            if m3_last_accept is not None and m3_start is not None:
                detections.append(
                    Detection(
                        pattern="TRIGEMINY",
                        beatNumber=m3_start,
                        endBeat=m3_last_accept,
                        time=_beat_time(samples, m3_start),
                    )
                )
            m3_start = idx
            m3_last_accept = None
        elif m3_state == "t7":
            m3_last_accept = idx
        elif m3_state == "t0":
            if m3_last_accept is not None and m3_start is not None:
                detections.append(
                    Detection(
                        pattern="TRIGEMINY",
                        beatNumber=m3_start,
                        endBeat=m3_last_accept,
                        time=_beat_time(samples, m3_start),
                    )
                )
            m3_start = None
            m3_last_accept = None

        steps.append(
            TraceStep(
                beat=idx,
                symbol=sym,
                m1=M1Step(state=m1_state, output=m1_out),
                m2=DFAStep(state=m2_state, accepted=(m2_state == "b5")),
                m3=DFAStep(state=m3_state, accepted=(m3_state == "t7")),
            )
        )

    # --- END Step (flush pending M1 burst & finalize open M2/M3 episodes) ---
    end_idx = len(beats) + 1
    end_m1_out = "none"
    if m1_state in {"q1", "q2", "q3"} and v_start is not None:
        end_m1_out = {"q1": "SINGLE_PVC", "q2": "COUPLET", "q3": "RUN"}[m1_state]
        detections.append(
            Detection(
                pattern=end_m1_out,  # type: ignore[arg-type]
                beatNumber=v_start,
                endBeat=len(beats),
                time=_beat_time(samples, v_start),
                length=v_count if end_m1_out == "RUN" else None,
            )
        )
        m1_state = "q0"

    if m2_last_accept is not None and m2_start is not None:
        detections.append(
            Detection(
                pattern="BIGEMINY",
                beatNumber=m2_start,
                endBeat=m2_last_accept,
                time=_beat_time(samples, m2_start),
            )
        )

    if m3_last_accept is not None and m3_start is not None:
        detections.append(
            Detection(
                pattern="TRIGEMINY",
                beatNumber=m3_start,
                endBeat=m3_last_accept,
                time=_beat_time(samples, m3_start),
            )
        )

    steps.append(
        TraceStep(
            beat=end_idx,
            symbol="END",
            m1=M1Step(state=m1_state, output=end_m1_out),
            m2=DFAStep(state=m2_state, accepted=(m2_state == "b5")),
            m3=DFAStep(state=m3_state, accepted=(m3_state == "t7")),
        )
    )

    # Order detections chronologically by start beat, then end beat
    detections.sort(key=lambda d: (d.beatNumber, d.endBeat))

    counts: Dict[Pattern, int] = {
        "SINGLE_PVC": 0,
        "COUPLET": 0,
        "RUN": 0,
        "BIGEMINY": 0,
        "TRIGEMINY": 0,
    }
    for d in detections:
        counts[d.pattern] += 1

    return (
        DetectResponse(detections=detections, counts=counts, beatCount=len(beats)),
        TraceResponse(steps=steps),
    )


def regex_verify_bursts(seq: str) -> Dict[str, int]:
    """Independent regex check for M1 burst counts."""
    return {
        "SINGLE_PVC": len(re.findall(r"(?<!V)V(?!V)", seq)),
        "COUPLET": len(re.findall(r"(?<!V)VV(?!V)", seq)),
        "RUN": len(re.findall(r"V{3,}", seq)),
    }