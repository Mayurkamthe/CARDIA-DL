# Automata-Integrated Deep Learning Approach for Arrhythmia Prediction Using MIT-BIH

A CNN-BiLSTM classifies heartbeats from raw ECG, and finite automata detect
ventricular rhythm patterns in the resulting beat sequence.

> **Disclaimer:** For education and research only. This is not a medical device
> or a diagnostic tool.

## Pipeline

```
raw ECG -> band-pass filter -> beat windows + RR intervals -> CNN-BiLSTM
        -> N / S / V / F / Q -> finite automata -> detected patterns
```

| Stage | What it does |
|---|---|
| CNN-BiLSTM | Classifies each beat into the five AAMI classes |
| M1 (Mealy machine) | Detects single PVC, couplet, run |
| M2 (DFA) | Detects bigeminy |
| M3 (DFA) | Detects trigeminy |

## Tech stack

- **Model:** Python, PyTorch, NumPy, SciPy, wfdb
- **Backend:** FastAPI
- **Mobile app:** React Native with Expo, TypeScript

## Setup

Requires Python 3.10+ and Node.js.

```bash
git clone https://github.com/Mayurkamthe/CARDIA-DL.git
cd CARDIA-DL/backend
python -m venv venv
source venv/bin/activate          # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
pytest
```

## Train and evaluate

From `backend/`:

```bash
python -m ml.download             # raw MIT-BIH signals (once)
python -m ml.train                # saves models/beatnet.pt
python -m evaluation.evaluate_dl  # saves evaluation/output/dl_report.json
```

The split is inter-patient (DS1 for training and validation, DS2 for testing).
The paced records 102, 104, 107 and 217 are excluded.

No trained model is included, so train it before using deep learning mode.

To check the automata alone against expert labels:
`python -m evaluation.evaluate`

## Run

Backend, from `backend/`:

```bash
uvicorn app.main:app --reload --host 0.0.0.0
```

App, from `frontend/`:

```bash
npm install
npx expo start
```

Set your computer's IP address in `frontend/src/constants/config.ts`. In the
app's Records screen, choose **Expert labels** or **Deep learning**.

## API

Interactive docs: `http://127.0.0.1:8000/docs`

| Endpoint | What it does |
|---|---|
| `GET /records` | Lists records |
| `POST /predict` | Predicted beats, confidence, agreement and patterns for a record |
| `POST /detect` | Patterns from typed beats or a record (`source`: `annotation` or `model`) |
| `POST /trace` | Automata states after every beat |

## Limitations

- Beat positions (R peaks) come from the MIT-BIH annotations.
- The model classifies recorded beats; it does not forecast future arrhythmia.
- S, F and Q beats are rare in the data and are likely to be harder to classify.

## Data

[MIT-BIH Arrhythmia Database](https://physionet.org/content/mitdb/) on PhysioNet.

## Credits

The automata engine and mobile app come from **CARDIA** (Cardiac Activity
Recognition through Deterministic Input Automata), by Group 4, BSCS 3-5,
Polytechnic University of the Philippines:
Gabriel Benedict T. Brillo, Matthew Sean Cody C. Mentes, Rosmel N. Santiago and
Diana Loreanne M. Zacarias. The deep learning stage was added on top of it.
