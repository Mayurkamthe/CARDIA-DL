import React, { useEffect, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { Screen } from '../components/ui';
import { BeatStrip } from '../components/BeatStrip';
import { C, useScale } from '../constants/theme';
import { trace } from '../api/client';
import { useApp } from '../state/AppContext';
import { TraceStep } from '../types/formats';

const M2_STATES = ['b0', 'b1', 'b2', 'b3', 'b4', 'b5'];
const WINDOW = 26;

export default function Step() {
  const s = useScale();
  const router = useRouter();
  const { request } = useApp();
  const { pos: p0, start: s0, count: c0 } = useLocalSearchParams<{ pos?: string; start?: string; count?: string }>();

  const [steps, setSteps] = useState<TraceStep[]>([]);
  const [pos, setPos] = useState(0);
  const [play, setPlay] = useState(false);
  const [err, setErr] = useState('');
  const offset = request?.record ? Number(s0 ?? 0) : 0;

  useEffect(() => {
    if (!request) return;
    setPlay(false);
    setErr('');
    const body = request.record ? { record: request.record, source: request.source, start: Number(s0 ?? 0), count: Number(c0 ?? 60) } : request;
    trace(body)
      .then((r) => { setSteps(r.steps); setPos(Math.min(Number(p0 ?? 0), r.steps.length)); })
      .catch((e) => setErr(e.message));
  }, [request, p0, s0, c0]);

  useEffect(() => {
    if (!play) return;
    const id = setInterval(() => setPos((p) => (p >= steps.length ? (setPlay(false), p) : p + 1)), 900);
    return () => clearInterval(id);
  }, [play, steps.length]);

  const cur = pos > 0 ? steps[pos - 1] : null;
  const nBeats = Math.max(steps.length - 1, 0);
  const m1 = cur?.m1.state ?? 'q0', m2 = cur?.m2.state ?? 'b0', m3 = cur?.m3.state ?? 't0';

  const allSyms = steps.filter((x) => x.symbol !== 'END').map((x) => x.symbol).join('');
  const curBeat = cur && cur.symbol !== 'END' ? cur.beat : undefined;
  const lo = Math.max(0, (curBeat ?? 1) - 1 - Math.floor(WINDOW / 2));
  const strip = allSyms.slice(lo, lo + WINDOW);

  const note = !cur ? 'All three machines begin in their start states.'
    : cur.symbol === 'END'
      ? (cur.m1.output !== 'none' ? `End of sequence. M1 reports ${cur.m1.output}.` : 'End of sequence. Nothing pending.')
      : [`Reading ${cur.symbol}.`,
         cur.m1.output !== 'none' && `M1 outputs ${cur.m1.output}.`,
         cur.m2.accepted && 'M2 accepts: bigeminy.',
         cur.m3.accepted && 'M3 accepts: trigeminy.'].filter(Boolean).join(' ');

  const W = { color: C.white };
  const tile = (name: string, state: string, hot: boolean) => (
    <View key={name} style={{ flex: 1, backgroundColor: hot ? C.red : C.gray, borderRadius: s(22), padding: s(12), alignItems: 'center' }}>
      <Text style={{ fontWeight: '700', fontSize: s(13), color: hot ? C.white : C.ink }}>{name}</Text>
      <Text style={{ fontWeight: '800', fontSize: s(24), color: hot ? C.white : C.ink }}>{state}</Text>
    </View>
  );
  const beatLabel = request?.record
    ? `Beat ${offset + Math.min(pos, nBeats)}`
    : `Beat ${Math.min(pos, nBeats)} of ${nBeats}`;

  if (!request) {
    return <Screen bg={C.ink}><Text style={[W, { fontSize: s(18), fontWeight: '700' }]}>No sequence yet. Open Detect first.</Text></Screen>;
  }

  return (
    <Screen bg={C.ink}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between' }}>
        <Pressable onPress={() => router.back()} accessibilityRole="button">
          <Text style={[W, { fontWeight: '700', fontSize: s(16) }]}>←  Back</Text>
        </Pressable>
        <Text style={[W, { fontWeight: '700', fontSize: s(16) }]}>{beatLabel}</Text>
      </View>
      {err ? <Text style={[W, { marginTop: s(20), fontSize: s(16) }]}>{err}</Text> : null}

      <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginTop: s(24) }}>
        {M2_STATES.map((st) => (
          <View key={st} style={{ width: s(42), height: s(42), borderRadius: s(21), alignItems: 'center', justifyContent: 'center',
            backgroundColor: st === m2 ? C.red : '#2A2A2A', borderWidth: st === 'b5' ? 3 : 0, borderColor: C.white }}>
            <Text style={[W, { fontWeight: '700', fontSize: s(13) }]}>{st}</Text>
          </View>
        ))}
      </View>
      <Text style={[W, { fontSize: s(20), fontWeight: '800', marginTop: s(18) }]}>M2 bigeminy · now in {m2}</Text>
      <Text style={[W, { fontSize: s(16), marginTop: s(6), minHeight: s(48) }]}>{note}</Text>

      {strip ? (
        <View style={{ marginTop: s(14) }}>
          <BeatStrip
            seq={strip}
            size={s(22)}
            gap={3}
            wrap
            cur={curBeat ? curBeat - lo : undefined}
          />
        </View>
      ) : null}

      <View style={{ flexDirection: 'row', gap: s(8), marginTop: s(20) }}>
        {tile('M1', m1, !!cur && cur.m1.output !== 'none')}
        {tile('M2', m2, !!cur && cur.m2.accepted)}
        {tile('M3', m3, !!cur && cur.m3.accepted)}
      </View>

      <View style={{ flexDirection: 'row', justifyContent: 'space-around', alignItems: 'center', backgroundColor: C.white,
        borderRadius: s(36), height: s(72), marginTop: s(22) }}>
        <Pressable accessibilityLabel="Previous beat" onPress={() => { setPlay(false); setPos(Math.max(0, pos - 1)); }}
          style={{ width: s(52), height: s(52), alignItems: 'center', justifyContent: 'center' }}>
          <Text style={{ fontSize: s(22) }}>◀</Text>
        </Pressable>
        <Pressable accessibilityLabel={play ? 'Pause' : 'Play'}
          onPress={() => { if (pos >= steps.length) setPos(0); setPlay(!play); }}
          style={{ width: s(60), height: s(60), borderRadius: s(30), backgroundColor: C.red, alignItems: 'center', justifyContent: 'center' }}>
          <Text style={{ color: C.white, fontSize: s(22) }}>{play ? '❚❚' : '▶'}</Text>
        </Pressable>
        <Pressable accessibilityLabel="Next beat" onPress={() => { setPlay(false); setPos(Math.min(steps.length, pos + 1)); }}
          style={{ width: s(52), height: s(52), alignItems: 'center', justifyContent: 'center' }}>
          <Text style={{ fontSize: s(22) }}>▶|</Text>
        </Pressable>
      </View>
    </Screen>
  );
}
