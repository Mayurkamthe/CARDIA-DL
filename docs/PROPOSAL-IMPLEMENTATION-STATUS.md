# Proposal implementation status

## Implemented

- The backend maps MIT-BIH beat annotations into N/S/V/F/Q and runs the M1
  Mealy machine, M2 bigeminy DFA, and M3 trigeminy DFA.
- The API and Expo app support typed sequences and all 44 non-paced records.
- Results include pattern counts and beat positions. The trace view advances one
  beat at a time and displays the state/output from all three machines.
- The tests compare all 90 transition entries with the proposal tables and
  cover representative detection, end-of-input, and trace cases.
- Data preparation retains the cardiologist rhythm annotations for bigeminy,
  trigeminy, and ventricular tachycardia. The evaluator compares overlapping
  episodes one-to-one, checks M1 counts against an independent regex, and
  records runtime against record length.

## Evaluation snapshot

The report in `backend/evaluation/output/` was generated on December 4, 2026,
from all 44 prepared records (100,733 beats):

| Check | Result |
|---|---:|
| M1 regex count mismatches | 0 |
| Bigeminy sensitivity / precision | 99.5% / 74.8% |
| Trigeminy sensitivity / precision | 100% / 63.8% |
| Run (VT episode) sensitivity / precision | 96.7% / 92.1% |
| Runtime vs. record length linear-fit R² | 0.84 |

The evaluation criteria are now measured, but precision is not perfect. In
particular, the current episode matching reports false positives for bigeminy
and trigeminy. Review those detections and the proposal's episode definitions
before claiming perfect agreement with the reference annotations.

## Scope

The app analyzes beat annotations; it does not process raw ECG waveforms or run
in real time. That matches the proposal's stated limitations. CARDIA is an
educational project, not a diagnostic tool.

## Reproduce the checks

From `backend/`:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m evaluation.evaluate
```

Evaluation outputs are `evaluation/output/evaluation_report.json`,
`evaluation/output/evaluation_records.csv`, and
`evaluation/output/runtime_plot.png`. Recreate the annotation metadata with
`python -m data_prep.prepare_mitbih` when the MIT-BIH annotations change.
