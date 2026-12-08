"""Beat windows and RR-interval features. Shared by training and the API."""
import numpy as np

FS = 360
PRE, POST = 90, 162          # 0.25 s before the R peak, 0.45 s after
WINDOW = PRE + POST
CLASSES = ["N", "S", "V", "F", "Q"]


def bandpass(x: np.ndarray) -> np.ndarray:
    """Zero-phase 0.5-40 Hz filter: removes baseline wander and mains noise."""
    from scipy.signal import butter, sosfiltfilt
    sos = butter(3, [0.5, 40], btype="bandpass", fs=FS, output="sos")
    return sosfiltfilt(sos, x).astype(np.float32)


def beat_features(signal: np.ndarray, r_samples) -> tuple:
    """Return (windows [n,1,WINDOW], rr [n,4]), one row per R peak.

    RR features are ratios to the record's own rhythm, so they carry timing
    information (important for S and V beats) across patients.
    """
    r = np.asarray(r_samples, dtype=np.int64)
    n = len(r)
    padded = np.pad(signal.astype(np.float32), (PRE, POST))
    x = np.stack([padded[s:s + WINDOW] for s in r])
    x = (x - x.mean(axis=1, keepdims=True)) / (x.std(axis=1, keepdims=True) + 1e-6)

    if n > 1:
        d = np.diff(r) / FS
        pre = np.concatenate([[d[0]], d])
        post = np.concatenate([d, [d[-1]]])
    else:
        pre = post = np.array([1.0])
    mean_rr = pre.mean()
    local = np.array([pre[max(0, i - 9):i + 1].mean() for i in range(n)])
    rr = np.stack([pre / mean_rr, post / mean_rr, pre / local, local / mean_rr], axis=1)
    return x[:, None, :].astype(np.float32), rr.astype(np.float32)
