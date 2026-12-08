from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field

Pattern = Literal["SINGLE_PVC", "COUPLET", "RUN", "BIGEMINY", "TRIGEMINY"]
Sym = Literal["N", "S", "V", "F", "Q"]
TraceSym = Literal["N", "S", "V", "F", "Q", "END"]


class Req(BaseModel):
    beats: Optional[str] = None
    record: Optional[str] = None
    start: Optional[int] = Field(default=0, ge=0)
    count: Optional[int] = Field(default=None, ge=1)
    source: Literal["annotation", "model"] = "annotation"


class Detection(BaseModel):
    pattern: Pattern
    beatNumber: int
    endBeat: int
    time: Optional[float] = None
    length: Optional[int] = None

    def to_contract_dict(self) -> dict:
        data = {
            "pattern": self.pattern,
            "beatNumber": self.beatNumber,
            "endBeat": self.endBeat,
            "time": self.time,
        }
        if self.length is not None:
            data["length"] = self.length
        return data


class DetectResponse(BaseModel):
    detections: List[Detection]
    counts: Dict[Pattern, int]
    beatCount: int


class M1Step(BaseModel):
    state: str
    output: str


class DFAStep(BaseModel):
    state: str
    accepted: bool


class TraceStep(BaseModel):
    beat: int
    symbol: TraceSym
    m1: M1Step
    m2: DFAStep
    m3: DFAStep


class TraceResponse(BaseModel):
    steps: List[TraceStep]