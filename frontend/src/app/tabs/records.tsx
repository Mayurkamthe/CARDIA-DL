
import React, { useEffect, useState } from 'react';
import { Alert, Text, View } from 'react-native';
import { useRouter } from 'expo-router';
import { Screen, Btn } from '../../components/ui';
import { C, useScale } from '../../constants/theme';
import { detect, getRecords } from '../../api/client';
import { useApp } from '../../state/AppContext';

export default function Records() {
  const s = useScale();
  const router = useRouter();
  const { setResult } = useApp();

  const [records, setRecords] = useState<string[]>([]);
  const [analyzedRecords, setAnalyzedRecords] = useState<string[]>([]);
  const [busy, setBusy] = useState<string | null>(null);
  const [err, setErr] = useState('');
  const [useModel, setUseModel] = useState(false);

  // Records excluded because they contain paced beats
  const excludedRecords = ['102', '104', '107', '217'];

  useEffect(() => {
    getRecords()
      .then((r) => setRecords(r.records))
      .catch((e) => setErr(e.message));
  }, []);

  async function analyze(rec: string) {
    setBusy(rec);

    try {
      const q = { record: rec, source: useModel ? ('model' as const) : ('annotation' as const) };
      setResult(await detect(q), q);

      // Mark record as analyzed after successful analysis
      setAnalyzedRecords((prev) =>
        prev.includes(rec) ? prev : [...prev, rec]
      );

      router.push('/results');
    } catch (e: any) {
      Alert.alert('Could not analyze', e.message);
    } finally {
      setBusy(null);
    }
  }

  // Combine available and excluded records
  const allRecords = [
    ...records.map((rec) => ({ rec, excluded: false })),
    ...excludedRecords.map((rec) => ({ rec, excluded: true }))
  ].sort((a, b) => Number(a.rec) - Number(b.rec));

  return (
    <Screen>
      <Text style={{ fontWeight: '700', fontSize: s(16) }}>
        Records
      </Text>

      <Text style={{
        fontSize: s(64),
        lineHeight: s(64),
        fontWeight: '800'
      }}>
        {records.length || 44}
      </Text>

      <Text style={{ fontSize: s(19), fontWeight: '800' }}>
        MIT-BIH records
      </Text>

      <Text style={{
        color: C.mid,
        marginTop: s(2),
        marginBottom: s(16),
        fontSize: s(15)
      }}>
        Paced records 102, 104, 107, and 217 are left out.
      </Text>

      <View style={{ flexDirection: 'row', gap: s(8), marginBottom: s(14) }}>
        <Btn label="Expert labels" kind={useModel ? 'outline' : 'dark'} onPress={() => setUseModel(false)} />
        <Btn label="Deep learning" kind={useModel ? 'dark' : 'outline'} onPress={() => setUseModel(true)} />
      </View>

      {err ? (
        <Text style={{ color: C.red, fontSize: s(15) }}>
          {err}
        </Text>
      ) : null}

      <View style={{ gap: s(8) }}>
        {allRecords.map(({ rec, excluded }) => {
          const analyzed = analyzedRecords.includes(rec);

          // Determine border color
          const borderColor = (excluded || analyzed)
            ? 'green'
            : 'red';

          return (
            <View
              key={rec}
              style={{
                flexDirection: 'row',
                alignItems: 'center',
                gap: s(14),
                backgroundColor: C.gray,
                borderRadius: s(20),
                padding: s(10),
                minHeight: s(64),
                borderWidth: s(2),
                borderColor: borderColor
              }}
            >
              <View style={{
                width: s(48),
                height: s(48),
                borderRadius: s(24),
                backgroundColor: C.white,
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <Text style={{ fontWeight: '800' }}>
                  {rec}
                </Text>
              </View>

              <View style={{ flex: 1 }}>
                <Text style={{
                  fontWeight: '800',
                  fontSize: s(17)
                }}>
                  Record {rec}
                </Text>

                <Text style={{ color: C.mid }}>
                  {excluded
                    ? 'Skipped: paced beats'
                    : analyzed
                      ? 'Analyzed'
                      : 'Not analyzed yet'}
                </Text>
              </View>

              {excluded ? (
                <Text style={{
                  color: 'green',
                  fontWeight: '700',
                  fontSize: s(15),
                  marginHorizontal: s(8)
                }}>
                  Excluded
                </Text>
              ) : (
                <Btn
                  label={busy === rec ? '...' : 'Analyze'}
                  onPress={() => analyze(rec)}
                  disabled={busy !== null}
                  style={{
                    minHeight: s(44),
                    paddingHorizontal: s(18)
                  }}
                />
              )}
            </View>
          );
        })}
      </View>
    </Screen>
  );
}
