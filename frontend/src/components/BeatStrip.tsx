import React from 'react';
import { View } from 'react-native';
import { Beat } from './Beat';
import { Sym } from '../types/formats';

export function BeatStrip({ seq, size = 24, gap = 3, wrap = false, cur }:
  { seq: string; size?: number; gap?: number; wrap?: boolean; cur?: number }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: wrap ? 'wrap' : 'nowrap', alignItems: 'center', gap }}>
      {seq.split('').map((c, i) => <Beat key={i} s={c as Sym} size={cur === i + 1 ? size + 10 : size} />)}
    </View>
  );
}
