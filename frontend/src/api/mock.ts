import { DetectResponse, TraceResponse } from '../types/formats';

export const MOCK_SEQ = 'NNVVNNNVNVNVNN';

export const MOCK_DETECT: DetectResponse = {
  "detections": [
    {
      "pattern": "COUPLET",
      "beatNumber": 3,
      "endBeat": 4,
      "time": null
    },
    {
      "pattern": "SINGLE_PVC",
      "beatNumber": 8,
      "endBeat": 8,
      "time": null
    },
    {
      "pattern": "BIGEMINY",
      "beatNumber": 8,
      "endBeat": 12,
      "time": null
    },
    {
      "pattern": "SINGLE_PVC",
      "beatNumber": 10,
      "endBeat": 10,
      "time": null
    },
    {
      "pattern": "SINGLE_PVC",
      "beatNumber": 12,
      "endBeat": 12,
      "time": null
    }
  ],
  "counts": {
    "SINGLE_PVC": 3,
    "COUPLET": 1,
    "RUN": 0,
    "BIGEMINY": 1,
    "TRIGEMINY": 0
  },
  "beatCount": 14
};

export const MOCK_TRACE: TraceResponse = {"steps": [{"beat": 1, "symbol": "N", "m1": {"state": "q0", "output": "none"}, "m2": {"state": "b0", "accepted": false}, "m3": {"state": "t0", "accepted": false}}, {"beat": 2, "symbol": "N", "m1": {"state": "q0", "output": "none"}, "m2": {"state": "b0", "accepted": false}, "m3": {"state": "t0", "accepted": false}}, {"beat": 3, "symbol": "V", "m1": {"state": "q1", "output": "none"}, "m2": {"state": "b1", "accepted": false}, "m3": {"state": "t1", "accepted": false}}, {"beat": 4, "symbol": "V", "m1": {"state": "q2", "output": "none"}, "m2": {"state": "b1", "accepted": false}, "m3": {"state": "t1", "accepted": false}}, {"beat": 5, "symbol": "N", "m1": {"state": "q0", "output": "COUPLET"}, "m2": {"state": "b2", "accepted": false}, "m3": {"state": "t2", "accepted": false}}, {"beat": 6, "symbol": "N", "m1": {"state": "q0", "output": "none"}, "m2": {"state": "b0", "accepted": false}, "m3": {"state": "t3", "accepted": false}}, {"beat": 7, "symbol": "N", "m1": {"state": "q0", "output": "none"}, "m2": {"state": "b0", "accepted": false}, "m3": {"state": "t0", "accepted": false}}, {"beat": 8, "symbol": "V", "m1": {"state": "q1", "output": "none"}, "m2": {"state": "b1", "accepted": false}, "m3": {"state": "t1", "accepted": false}}, {"beat": 9, "symbol": "N", "m1": {"state": "q0", "output": "SINGLE_PVC"}, "m2": {"state": "b2", "accepted": false}, "m3": {"state": "t2", "accepted": false}}, {"beat": 10, "symbol": "V", "m1": {"state": "q1", "output": "none"}, "m2": {"state": "b3", "accepted": false}, "m3": {"state": "t1", "accepted": false}}, {"beat": 11, "symbol": "N", "m1": {"state": "q0", "output": "SINGLE_PVC"}, "m2": {"state": "b4", "accepted": false}, "m3": {"state": "t2", "accepted": false}}, {"beat": 12, "symbol": "V", "m1": {"state": "q1", "output": "none"}, "m2": {"state": "b5", "accepted": true}, "m3": {"state": "t1", "accepted": false}}, {"beat": 13, "symbol": "N", "m1": {"state": "q0", "output": "SINGLE_PVC"}, "m2": {"state": "b4", "accepted": false}, "m3": {"state": "t2", "accepted": false}}, {"beat": 14, "symbol": "N", "m1": {"state": "q0", "output": "none"}, "m2": {"state": "b0", "accepted": false}, "m3": {"state": "t3", "accepted": false}}, {"beat": 15, "symbol": "END", "m1": {"state": "q0", "output": "none"}, "m2": {"state": "b0", "accepted": false}, "m3": {"state": "t3", "accepted": false}}]};

export const MOCK_RECORDS = ['100', '101', '103', '105', '106'];
