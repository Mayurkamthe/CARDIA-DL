"""Load the trained model and turn a record's raw ECG into a beat string."""
from functools import lru_cache
from pathlib import Path
from typing import List, Tuple

import numpy as np

from .signal import CLASSES, beat_features

ROOT = Path(__file__).resolve().parent.parent
MODEL_PATH = ROOT / "models" / "beatnet.pt"
SIGNAL_DIR = ROOT / "data" / "signals"


@lru_cache(maxsize=1)
def load_model(path: str):
    import torch
    from .model import BeatNet

    model = BeatNet()
    model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return model.eval()


def classify(model, x: np.ndarray, rr: np.ndarray, batch: int = 512) -> Tuple[List[str], np.ndarray]:
    import torch

    probs = []
    with torch.no_grad():
        for i in range(0, len(x), batch):
            logits = model(torch.from_numpy(x[i:i + batch]), torch.from_numpy(rr[i:i + batch]))
            probs.append(torch.softmax(logits, dim=1).numpy())
    p = np.concatenate(probs)
    return [CLASSES[i] for i in p.argmax(axis=1)], p.max(axis=1)


@lru_cache(maxsize=48)
def predict_record(record: str) -> Tuple[tuple, tuple]:
    """Predicted (beats, confidences) for a whole record.

    The full record is always classified, so RR features match training even
    when the API later returns only a window of it.
    """
    signal_file = SIGNAL_DIR / f"{record}.npz"
    if not MODEL_PATH.exists():
        raise FileNotFoundError("No trained model yet. Run: python -m ml.train")
    if not signal_file.exists():
        raise FileNotFoundError(f"No signal for record {record}. Run: python -m ml.download")
    data = np.load(signal_file)
    x, rr = beat_features(data["signal"], data["samples"])
    beats, conf = classify(load_model(str(MODEL_PATH)), x, rr)
    return tuple(beats), tuple(round(float(c), 4) for c in conf)
