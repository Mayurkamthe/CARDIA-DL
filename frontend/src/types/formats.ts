export type Pattern = 'SINGLE_PVC' | 'COUPLET' | 'RUN' | 'BIGEMINY' | 'TRIGEMINY';
export type Sym = 'N' | 'S' | 'V' | 'F' | 'Q';

export interface Req { beats?: string; record?: string; start?: number; count?: number; source?: 'annotation' | 'model' }
export interface Detection {
  pattern: Pattern; beatNumber: number; endBeat: number; time: number | null; length?: number;
}
export interface DetectResponse { detections: Detection[]; counts: Record<Pattern, number>; beatCount: number }
export interface TraceStep {
  beat: number; symbol: Sym | 'END';
  m1: { state: string; output: string };
  m2: { state: string; accepted: boolean };
  m3: { state: string; accepted: boolean };
}
export interface TraceResponse { steps: TraceStep[] }
