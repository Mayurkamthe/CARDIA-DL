import React from 'react';
import { Text, View } from 'react-native';
import { Screen } from '../../components/ui';
import { BeatStrip } from '../../components/BeatStrip';
import { C, useScale } from '../../constants/theme';

const MACHINES = [
  { name: 'M1 · Burst detector', type: 'Mealy machine', states: 4, seq: 'VVV', note: 'Outputs single PVC, couplet, or run' },
  { name: 'M2 · Bigeminy', type: 'DFA, accepts V N V N V', states: 6, seq: 'VNVNV', note: 'Accepting state b5' },
  { name: 'M3 · Trigeminy', type: 'DFA, accepts V N N V N N V', states: 8, seq: 'VNNVNNV', note: 'Accepting state t7' },
];

export default function Machines() {
  const s = useScale();
  return (
    <Screen>
      <Text style={{ fontWeight: '700', fontSize: s(16) }}>Machines</Text>
      <Text style={{ fontSize: s(40), fontWeight: '800', lineHeight: s(42), marginVertical: s(6) }}>Three small machines</Text>
      <View style={{ gap: s(12), marginTop: s(14) }}>
        {MACHINES.map((m) => (
          <View key={m.name} style={{ backgroundColor: C.gray, borderRadius: s(28), padding: s(20), minHeight: s(168), justifyContent: 'space-between' }}>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '800', fontSize: s(17) }}>{m.name}</Text>
                <Text style={{ color: C.mid, fontSize: s(14) }}>{m.type}</Text>
              </View>
              <View style={{ alignItems: 'flex-end' }}>
                <Text style={{ fontSize: s(56), lineHeight: s(56), fontWeight: '800' }}>{m.states}</Text>
                <Text style={{ fontWeight: '700', fontSize: s(13) }}>states</Text>
              </View>
            </View>
            <BeatStrip seq={m.seq} size={s(30)} gap={4} />
            <Text style={{ color: C.mid, fontSize: s(14) }}>{m.note}</Text>
          </View>
        ))}
      </View>
    </Screen>
  );
}
