from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .automata import run_automata
from .loader import list_available_records, resolve_input
from .models import Req

app = FastAPI(
    title="CARDIA API",
    description="Automata-Integrated Deep Learning Approach for Arrhythmia Prediction Using MIT-BIH",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"error": str(exc.detail)})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"error": "Invalid request payload."})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/records")
def get_records():
    return {"records": list_available_records()}


@app.post("/detect")
def detect(req: Req):
    try:
        beats, samples = resolve_input(req)
        detect_res, _ = run_automata(beats, samples)
        return {
            "detections": [d.to_contract_dict() for d in detect_res.detections],
            "counts": detect_res.counts,
            "beatCount": detect_res.beatCount,
        }
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/trace")
def trace(req: Req):
    try:
        beats, samples = resolve_input(req)
        _, trace_res = run_automata(beats, samples)
        return trace_res.model_dump()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@app.post("/predict")
def predict(req: Req):
    """Deep learning beats for a record, compared with the cardiologist labels."""
    try:
        req = req.model_copy(update={"source": "model"})
        beats, samples = resolve_input(req)
        reference, _ = resolve_input(req.model_copy(update={"source": "annotation"}))
        from ml.predict import predict_record
        start = req.start or 0
        confidence = predict_record(req.record.strip())[1][start:start + len(beats)]
        detect_res, _ = run_automata(beats, samples)
        return {
            "beats": "".join(beats),
            "confidence": list(confidence),
            "agreement": sum(a == b for a, b in zip(beats, reference)) / len(beats),
            "detections": [d.to_contract_dict() for d in detect_res.detections],
            "counts": detect_res.counts,
            "beatCount": detect_res.beatCount,
        }
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
