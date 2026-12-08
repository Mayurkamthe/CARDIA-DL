import React, { useState } from 'react';
import { ActivityIndicator, Alert, Pressable, Text, View } from 'react-native';
import { useRouter } from 'expo-router';
import { Screen, Btn } from '../../components/ui';
import { Beat } from '../../components/Beat';
import { BeatStrip } from '../../components/BeatStrip';
import { C, useScale } from '../../constants/theme';
import { beatsFor, detect } from '../../api/client';
import { USE_MOCK } from '../../constants/config';
import { useApp } from '../../state/AppContext';
import { Sym } from '../../types/formats';

const KEYS: Sym[] = ['N', 'S', 'V', 'F', 'Q'];
const EXAMPLES: [string, string][] = [
  ['Couplet', 'NNVVNN'], ['Run of 4', 'NVVVVN'], ['Bigeminy', 'NVNVNVN'],
  ['Trigeminy', 'NVNNVNNVN'], ['All normal', 'NNNNNNNN'],
];

export default function Detect() {
  const s = useScale();
  const router = useRouter();
  const { setResult } = useApp();
  const [seq, setSeq] = useState('');
  const [busy, setBusy] = useState(false);

  async function go() {
    if (!seq) return Alert.alert('Nothing to analyze', 'Add at least one beat.');
    setBusy(true);
    try {
      const q = { beats: beatsFor(seq) };
      setResult(await detect(q), q);
      router.replace('/tabs');
    } catch (e: any) {
      Alert.alert('Could not detect', e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Screen bg={C.gray}>
      <Text style={{ fontWeight: '700', fontSize: s(16) }}>Detect</Text>
      {USE_MOCK && <Text style={{ color: C.red, fontSize: s(13), fontWeight: '700' }}>Placeholder mode: results are sample data.</Text>}
      <Text style={{ fontSize: s(40), fontWeight: '800', lineHeight: s(42), marginTop: s(6) }}>What did the heart do?</Text>

      <View style={{ backgroundColor: C.white, borderRadius: s(30), padding: s(18), minHeight: s(150), marginTop: s(20) }}>
        {seq ? <BeatStrip seq={seq} size={s(34)} gap={s(5)} wrap /> : <Text style={{ color: C.mid, fontSize: s(16) }}>Tap the shapes below to add beats.</Text>}
      </View>

      <View style={{ flexDirection: 'row', gap: s(8), marginTop: s(14) }}>
        {KEYS.map((k) => (
          <Pressable key={k} accessibilityLabel={`Add ${k}`} onPress={() => seq.length < 400 && setSeq(seq + k)}
            style={{ flex: 1, height: s(62), borderRadius: s(22), backgroundColor: C.white, alignItems: 'center', justifyContent: 'center' }}>
            <Beat s={k} size={s(36)} />
          </Pressable>
        ))}
        <Pressable accessibilityLabel="Delete last beat" onPress={() => setSeq(seq.slice(0, -1))} onLongPress={() => setSeq('')}
          style={{ flex: 1, height: s(62), borderRadius: s(22), backgroundColor: C.ink, alignItems: 'center', justifyContent: 'center' }}>
          <Text style={{ color: C.white, fontSize: s(22) }}>⌫</Text>
        </Pressable>
      </View>
      <Text style={{ color: C.mid, fontSize: s(13), marginTop: s(6) }}>Hold ⌫ to clear.</Text>

      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: s(8), marginTop: s(14) }}>
        {EXAMPLES.map(([label, v]) => <Btn key={label} label={label} kind="outline" onPress={() => setSeq(v)} style={{ minHeight: s(44), paddingHorizontal: s(16) }} />)}
      </View>

      <Btn label={busy ? 'Detecting...' : 'Detect patterns'} onPress={go} disabled={busy} style={{ marginTop: s(24), minHeight: s(60) }} />
      {busy && <ActivityIndicator style={{ marginTop: s(12) }} />}
    </Screen>
  );
}
