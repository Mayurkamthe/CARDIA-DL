import React, { createContext, useContext, useState } from 'react';
import { DetectResponse, Req } from '../types/formats';

interface S {
  result: DetectResponse | null;
  request: Req | null;
  setResult: (r: DetectResponse, q: Req) => void;
}
const Ctx = createContext<S>(null as unknown as S);
export const useApp = () => useContext(Ctx);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [result, setR] = useState<DetectResponse | null>(null);
  const [request, setQ] = useState<Req | null>(null);
  return (
    <Ctx.Provider value={{ result, request, setResult: (r, q) => { setR(r); setQ(q); } }}>
      {children}
    </Ctx.Provider>
  );
}
