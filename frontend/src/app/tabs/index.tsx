import React from 'react';
import { Image, Text, View } from 'react-native';
import { useRouter } from 'expo-router';
import { Head } from 'expo-router/head';
import { Screen, Btn, Pill } from '../../components/ui';
import { Beat } from '../../components/Beat';
import { BeatStrip } from '../../components/BeatStrip';
import { C, LABEL, SHAPE, useScale } from '../../constants/theme';
import { useApp } from '../../state/AppContext';

const TILES = ['COUPLET', 'BIGEMINY', 'SINGLE_PVC', 'TRIGEMINY'] as const;

export default function Home() {
  const s = useScale();
  const router = useRouter();
  const { result } = useApp();
  const total = result ? Object.values(result.counts).reduce((a, b) => a + b, 0) : 0;

  return (
    <Screen>
      <Head>
        <link rel="icon" type="image/png" href="/favicon-cardia.png?v=8" />
      </Head>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: s(2) }}>
          <Image
            source={require('../../../assets/images/cardia-home-mark.png')}
            accessibilityLabel="CARDIA heart monitor logo"
            resizeMode="contain"
            style={{ width: s(54), height: s(51), backgroundColor: C.white }}
          />
          <Text style={{ fontWeight: '800', fontSize: s(32), color: C.red }}>ARDIA</Text>
        </View>
        <Pill text="Educational use" bg={C.gray} />
      </View>

      <Text style={{ fontSize: s(19), fontWeight: '700', marginTop: s(26) }}>
        {result ? 'Your last sequence had' : 'No sequence analyzed yet'}
      </Text>
      <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: s(8) }}>
        <Text style={{ fontSize: s(150), lineHeight: s(150), fontWeight: '800', letterSpacing: -s(4) }}>{total}</Text>
        <Beat s="V" size={s(44)} />
      </View>
      <Text style={{ fontWeight: '700', color: C.mid, fontSize: s(16) }}>
        {result ? `patterns in ${result.beatCount} beats` : 'Open Detect to begin'}
      </Text>

      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: s(10), marginTop: s(18) }}>
        <Btn label="Open results" onPress={() => router.push('/results')} disabled={!result} />
        <Btn label="New sequence" kind="outline" onPress={() => router.push('/tabs/detect')} />
      </View>

      <Text style={{ fontSize: s(22), fontWeight: '800', marginTop: s(26), marginBottom: s(10) }}>Pattern highlights</Text>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: s(12) }}>
        {TILES.map((p) => {
          const n = result?.counts[p] ?? 0;
          const color = !result ? C.mid : n ? C.red : C.green;
          return (
            <View key={p} style={{ flexGrow: 1, flexBasis: '45%', minHeight: s(132), backgroundColor: C.gray,
              borderRadius: s(24), padding: s(16), justifyContent: 'space-between' }}>
              <Text style={{ fontWeight: '800', fontSize: s(16) }}>{LABEL[p]}</Text>
              <BeatStrip seq={SHAPE[p]} size={s(16)} gap={2} />
              <Text style={{ fontSize: s(44), fontWeight: '800', color }}>{n}</Text>
            </View>
          );
        })}
      </View>
      <Text style={{ marginTop: s(12), color: C.mid, fontSize: s(13), fontWeight: '700' }}>
        Red: pattern found. Green: none found.
      </Text>
    </Screen>
  );
}
