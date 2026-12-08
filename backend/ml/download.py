"""Download raw MIT-BIH signals (first lead, usually MLII) for the 44 records."""
import json

import numpy as np
import wfdb

from app.loader import DATA_DIR, MITBIH_RECORDS
from .predict import SIGNAL_DIR
from .signal import bandpass


def main() -> None:
    SIGNAL_DIR.mkdir(parents=True, exist_ok=True)
    for rec in MITBIH_RECORDS:
        print(f"Downloading {rec}...")
        record = wfdb.rdrecord(rec, pn_dir="mitdb")
        # Record 114 stores MLII as the second channel.
        channel = record.sig_name.index("MLII") if "MLII" in record.sig_name else 0
        samples = json.loads((DATA_DIR / f"{rec}.json").read_text())["samples"]
        np.savez_compressed(
            SIGNAL_DIR / f"{rec}.npz",
            signal=bandpass(record.p_signal[:, channel]),
            samples=np.array(samples, dtype=np.int64),
        )


if __name__ == "__main__":
    main()
