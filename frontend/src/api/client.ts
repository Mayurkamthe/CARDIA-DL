import { API_URL, USE_MOCK } from '../constants/config';
import { MOCK_DETECT, MOCK_RECORDS, MOCK_SEQ, MOCK_TRACE } from './mock';
import { DetectResponse, Req, TraceResponse } from '../types/formats';

async function call<T>(path: string, body?: object): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      method: body ? 'POST' : 'GET',
      headers: { 'Content-Type': 'application/json' },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error('Cannot reach the server. Check API_URL and that the phone and laptop use the same wifi.');
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error ?? 'Request failed');
  return data as T;
}

export const beatsFor = (typed: string) => (USE_MOCK ? MOCK_SEQ : typed);

export const detect = (b: Req) => (USE_MOCK ? Promise.resolve(MOCK_DETECT) : call<DetectResponse>('/detect', b));
export const trace = (b: Req) => (USE_MOCK ? Promise.resolve(MOCK_TRACE) : call<TraceResponse>('/trace', b));
export const getRecords = () => (USE_MOCK ? Promise.resolve({ records: MOCK_RECORDS }) : call<{ records: string[] }>('/records'));
