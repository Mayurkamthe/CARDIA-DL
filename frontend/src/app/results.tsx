import React, { useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { useRouter } from 'expo-router';
import { Screen, Btn, Pill } from '../components/ui';
import { Beat } from '../components/Beat';
import { BeatStrip } from '../components/BeatStrip';
import { C, LABEL, useScale } from '../constants/theme';
import { useApp } from '../state/AppContext';
import { Detection } from '../types/formats';

export default function Results() {
  const s = useScale();
  const router = useRouter();
  const { result, request } = useApp();
  const [hoveredStep, setHoveredStep] = useState<number | null>(null);
  const [pressedStep, setPressedStep] = useState<number | null>(null);
  const [backHovered, setBackHovered] = useState(false);
  const [backPressed, setBackPressed] = useState(false);

  if (!result || !request) {
    return (
      <Screen bg={C.gray}>
        <Text style={{ fontSize: s(18), fontWeight: '700' }}>No sequence yet. Open Detect first.</Text>
        <Btn label="Start a sequence" onPress={() => router.push('/tabs/detect')} style={{ marginTop: s(18) }} />
      </Screen>
    );
  }

  const total = result.detections.length;
  const typed = !!request.beats;
  const shown = result.detections.slice(0, 60);
  const patternOrder = ['SINGLE_PVC', 'COUPLET', 'BIGEMINY', 'RUN', 'TRIGEMINY'] as const;
  const nonZero = patternOrder.filter((pattern) => result.counts[pattern] > 0);
  const noRunOrTrigeminy = result.counts.RUN === 0 && result.counts.TRIGEMINY === 0;

  function openSteps(d: Detection) {
    const target = d.pattern === 'BIGEMINY' || d.pattern === 'TRIGEMINY' ? d.endBeat : d.endBeat + 1;
    if (typed) {
      router.push({ pathname: '/step', params: { pos: String(target) } });
    } else {
      const start = Math.max(0, d.beatNumber - 8);
      const count = d.endBeat - d.beatNumber + 17;
      router.push({ pathname: '/step', params: { start: String(start), count: String(count), pos: String(target - start) } });
    }
  }

  return (
    <Screen bg={C.gray}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Pressable
          onPress={() => router.back()}
          onHoverIn={() => setBackHovered(true)}
          onHoverOut={() => setBackHovered(false)}
          onPressIn={() => setBackPressed(true)}
          onPressOut={() => setBackPressed(false)}
          accessibilityRole="button"
          accessibilityLabel="Back to sequence"
          style={{
            width: s(40),
            height: s(40),
            borderRadius: s(20),
            alignItems: 'center',
            justifyContent: 'center',
            backgroundColor: backHovered || backPressed ? C.red : 'transparent',
            cursor: 'pointer',
          }}
        >
          <Text style={{ fontWeight: '800', fontSize: s(30), lineHeight: s(34), color: backHovered || backPressed ? C.white : C.ink, cursor: 'pointer' }}>←</Text>
        </Pressable>
        <Text style={{ fontWeight: '700', fontSize: s(20), marginLeft: s(4) }}>Sequence</Text>
      </View>

      <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: s(6), marginTop: s(14) }}>
        <Text style={{ fontSize: s(150), lineHeight: s(150), fontWeight: '800', letterSpacing: -s(4) }}>{total}</Text>
        <Beat s="V" size={s(46)} />
      </View>
      <Text style={{ fontSize: s(20), fontWeight: '800' }}>
        detections in {result.beatCount} beats{request.record ? ` (record ${request.record}${request.source === 'model' ? ', model' : ''})` : ''}
      </Text>

      {typed && (
        <View style={{ marginTop: s(16) }}>
          <BeatStrip
            seq={request.beats!}
            size={s(22)}
            gap={3}
            wrap
          />
        </View>
      )}

      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: s(8), marginTop: s(16) }}>
        {nonZero.map((pattern) => (
          <Pill key={pattern} text={`${result.counts[pattern]} ${LABEL[pattern].toLowerCase()}`} />
        ))}
        {noRunOrTrigeminy && <Pill text="0 run · 0 trigeminy" />}
        {nonZero.length === 0 && <Pill text="No pattern found" />}
      </View>
      {total === 0 && (
        <Text style={{ marginTop: s(14), color: C.mid, fontSize: s(15) }}>
          Every machine stayed in or returned to its start state. This is the expected result for a normal rhythm.
        </Text>
      )}

      <View style={{ marginTop: s(18), gap: s(8) }}>
        {shown.map((d, i) => (
          <View key={i} style={{ flexDirection: 'row', alignItems: 'center', gap: s(14), backgroundColor: C.white,
            borderRadius: s(24), paddingVertical: s(10), paddingHorizontal: s(16), minHeight: s(56) }}>
            <Beat s="V" size={s(30)} />
            <View style={{ flex: 1 }}>
              <Text style={{ fontWeight: '800', fontSize: s(16) }}>{LABEL[d.pattern]}{d.length ? ` (${d.length})` : ''}</Text>
              <Text style={{ color: C.mid, fontSize: s(14) }}>
                {d.beatNumber === d.endBeat ? `beat ${d.beatNumber}` : `beats ${d.beatNumber} to ${d.endBeat}`}
                {d.time != null ? ` · ${d.time}s` : ''}
              </Text>
            </View>
            <Pressable
              onPress={() => openSteps(d)}
              onHoverIn={() => setHoveredStep(i)}
              onHoverOut={() => setHoveredStep(null)}
              onPressIn={() => setPressedStep(i)}
              onPressOut={() => setPressedStep(null)}
              accessibilityRole="button"
              accessibilityLabel={`${LABEL[d.pattern]}, see steps`}
              style={{
                backgroundColor: hoveredStep === i || pressedStep === i ? C.green : 'transparent',
                borderRadius: 999,
                paddingVertical: s(7),
                paddingHorizontal: s(12),
              }}
            >
              <Text style={{ fontWeight: '700', fontSize: s(15), color: hoveredStep === i || pressedStep === i ? C.white : C.ink }}>
                Steps
              </Text>
            </Pressable>
          </View>
        ))}
        {total > shown.length && <Text style={{ color: C.mid }}>Showing the first {shown.length} of {total}.</Text>}
      </View>

      <Text style={{ color: C.mid, fontSize: s(13), marginTop: s(12) }}>Educational use only. Not a diagnostic tool.</Text>
    </Screen>
  );
}
