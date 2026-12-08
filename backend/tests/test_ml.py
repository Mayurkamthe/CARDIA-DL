import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.append(str(Path(__file__).resolve().parent.parent))
from app.loader import resolve_input
from app.models import Req
from ml import predict
from ml.signal import WINDOW, beat_features
from ml.splits import DS1, DS2, TRAIN, VALIDATION


def test_features_shape_including_edge_beats():
    x, rr = beat_features(np.random.randn(2000), [5, 400, 760, 1995])
    assert x.shape == (4, 1, WINDOW) and rr.shape == (4, 4)
    assert np.isfinite(x).all() and np.isfinite(rr).all()


def test_split_has_no_patient_overlap():
    assert not set(DS1) & set(DS2)
    assert not set(TRAIN) & set(VALIDATION)
    assert len(DS1) + len(DS2) == 44


def test_model_source_needs_a_record():
    with pytest.raises(ValueError):
        resolve_input(Req(beats="NNV", source="model"))


def test_missing_model_is_reported(monkeypatch, tmp_path):
    monkeypatch.setattr(predict, "MODEL_PATH", tmp_path / "none.pt")
    predict.predict_record.cache_clear()
    with pytest.raises(FileNotFoundError):
        resolve_input(Req(record="100", source="model"))
