# CARDIA

**Cardiac Activity Recognition through Deterministic Input Automata**

**Automata-Integrated Deep Learning Approach for Arrhythmia Prediction Using MIT-BIH**

An educational ECG event sequence detector using finite automata. CARDIA reads
heartbeats as N/S/V/F/Q symbols from the MIT-BIH Arrhythmia Database and detects
single PVCs, couplets, runs, bigeminy, and trigeminy.

> **Disclaimer:** This project is for education only. It is not a diagnostic
> tool and does not replace a cardiologist.

**ECG Event Sequence Detector Using Finite Automata, with a Mobile Application**
COSC 302 – Automata and Language Theory · Polytechnic University of the Philippines – Sta. Mesa, A.Y. 2026-2027
BSCS 3-5 · Instructor: Prof. Ria A. Sagum

## How it works

Each heartbeat is mapped to one of five symbols (N, S, V, F, Q). The sequence is
read one beat at a time by three machines:

| Machine | Type | Detects |
|---|---|---|
| M1 | Mealy machine | Single PVC, couplet, run |
| M2 | DFA | Bigeminy (V N V N V) |
| M3 | DFA | Trigeminy (V N N V N N V) |

A sequence of only N beats keeps every machine in its start state and reports no
pattern. The program stops when the input ends, and M1 reports any pending burst
at that point.

## Deep learning stage

A 1D CNN + BiLSTM (`backend/ml/`) classifies each heartbeat from the raw ECG
into N/S/V/F/Q. The automata then read that predicted sequence.

```
raw ECG -> filter -> beat windows + RR intervals -> CNN-BiLSTM -> N/S/V/F/Q -> M1, M2, M3
```

From `backend/`:

```bash
python -m ml.download             # raw signals from PhysioNet (once)
python -m ml.train                # train on DS1, saves models/beatnet.pt
python -m evaluation.evaluate_dl  # test on DS2 (unseen patients)
```

Then restart the API, open Records and choose **Deep learning**. `POST /predict`
returns predicted beats, confidence and agreement with the expert labels.

Limitations: beat positions (R peaks) come from the MIT-BIH annotations; there is
no QRS detector yet. The model labels recorded beats and does not forecast future
arrhythmia. Records in DS1 were used for training or model selection, so judge
accuracy only on DS2. S, F and Q are rare and usually score much lower than N and V.

## App screens

Home · Detect · Results · Step through · Machines · Records

The Step through screen shows how M1, M2, and M3 change state on each beat. In the
app, beats are shown as shapes: a green circle for N, a red starburst for V, and
grey outlines for S, F, and Q.

## Tech stack

| Part | Language | Framework / tools |
|---|---|---|
| Mobile app | TypeScript | React Native with Expo (Expo Router), react-native-svg |
| Backend | Python | FastAPI, wfdb |
| Evaluation | Python | pytest, matplotlib |
| Diagrams | | JFLAP |

## Folders

```
backend/    Python engine, API, data prep, evaluation, tests
frontend/   Expo mobile app (code is in frontend/src)
docs/       Diagrams, paper drafts, screenshots
```

## Run the app (frontend)

Requires Node.js and the **Expo Go** app on your phone (same wifi as your laptop),
or an Android emulator.

```bash
cd frontend
npm install
npx expo start
```

Scan the QR code with Expo Go, or press `a` to open the Android emulator. If the
QR code will not connect, use `npx expo start --tunnel`.

### Backend connection

The app currently uses the real backend. Set the backend computer's reachable
IPv4 address in `frontend/src/constants/config.ts`; do not use `localhost` when
opening the app on a phone.

For sample data during frontend-only work, set `USE_MOCK = true`.

## Run the backend

Requires Python 3.10 or newer.

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate        # Windows
pip install -r requirements.txt
pytest                         # all tests should pass
uvicorn app.main:app --reload --host 0.0.0.0
```

Open `http://127.0.0.1:8000/docs` to try the API in the browser.

### Load the MIT-BIH data (once)

```bash
python -m data_prep.prepare_mitbih
```

### Evaluation

```bash
python -m evaluation.evaluate
```

The evaluator writes `evaluation/output/evaluation_report.json`,
`evaluation/output/evaluation_records.csv`, and
`evaluation/output/runtime_plot.png`. Run data preparation again after changes
to annotation extraction so records include rhythm episode labels for bigeminy,
trigeminy, and ventricular tachycardia. The evaluator reports sensitivity and
precision only when all 44 records have checked rhythm annotations; missing
annotations are reported as unavailable rather than treated as zero detections.

## API

When the backend is running locally, open the interactive API docs at
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). The API base URL is
`http://127.0.0.1:8000`.

| Endpoint | What it does |
|---|---|
| `GET /records` | Lists the available records |
| `POST /detect` | Returns detections and counts for a beat string or a record |
| `POST /trace` | Returns the state of each machine after every beat |

Request and response types are defined in `backend/app/models.py` and
`frontend/src/types/formats.ts`.

## Data

Beat annotations come from the
[MIT-BIH Arrhythmia Database](https://physionet.org/content/mitdb/) on PhysioNet.
The paced records (102, 104, 107, 217) are excluded, which leaves 44 records.

## Troubleshooting

- **`npm` is blocked in PowerShell:** run
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then reopen the terminal.
- **`npx expo start` says package.json does not exist:** you are not inside the
  `frontend` folder.
- **Phone cannot reach the backend:** use the laptop's IP address instead of
  `localhost`, keep both on the same wifi, and start the server with `--host 0.0.0.0`.

## Team

**Group 4** · BSCS 3-5

- Brillo, Gabriel Benedict T.
- Mentes, Matthew Sean Cody C.
- Santiago, Rosmel N.
- Zacarias, Diana Loreanne M.
