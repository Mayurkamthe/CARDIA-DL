import React from 'react';
import Svg, { Circle, Polygon, Rect, Text as SvgText } from 'react-native-svg';
import { C } from '../constants/theme';
import { Sym } from '../types/formats';

const BURST = Array.from({ length: 20 }, (_, i) => {
  const r = i % 2 ? 38 : 48, a = (Math.PI * i) / 10;
  return `${50 + r * Math.sin(a)},${50 - r * Math.cos(a)}`;
}).join(' ');

export function Beat({ s, size = 28 }: { s: Sym; size?: number }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 100 100" accessibilityLabel={`${s} beat`}>
      {s === 'N' && <Circle cx="50" cy="50" r="46" fill={C.green} />}
      {s === 'V' && <Polygon points={BURST} fill={C.red} />}
      {s === 'S' && <Rect x="19" y="19" width="62" height="62" rx="18" rotation={45} origin="50, 50" fill={C.diamond} stroke={C.ink} strokeWidth="5" />}
      {s === 'F' && <Rect x="12" y="12" width="76" height="76" rx="22" fill="#fff" stroke={C.ink} strokeWidth="5" />}
      {s === 'Q' && <Circle cx="50" cy="50" r="42" fill="none" stroke={C.ink} strokeWidth="6" strokeDasharray="10 9" />}
      <SvgText x="50" y="63" textAnchor="middle" fontSize="38" fontWeight="bold"
        fill={s === 'N' || s === 'V' ? '#fff' : C.ink}>{s}</SvgText>
    </Svg>
  );
}
