import React from 'react';
import { Pressable, ScrollView, Text, View, ViewStyle } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { C, useScale } from '../constants/theme';

export function Screen({ children, bg = C.white }: { children: React.ReactNode; bg?: string }) {
  const s = useScale();
  return (
    <SafeAreaView edges={['top']} style={{ flex: 1, backgroundColor: bg }}>
      <ScrollView contentContainerStyle={{ padding: s(22), paddingBottom: s(130) }} keyboardShouldPersistTaps="handled">
        {children}
      </ScrollView>
    </SafeAreaView>
  );
}

export function Btn({ label, onPress, kind = 'dark', disabled, style }:
  { label: string; onPress: () => void; kind?: 'dark' | 'outline' | 'red' | 'light'; disabled?: boolean; style?: ViewStyle }) {
  const s = useScale();
  const bg = { dark: C.ink, outline: 'transparent', red: C.red, light: C.gray }[kind];
  const fg = kind === 'dark' || kind === 'red' ? C.white : C.ink;
  return (
    <Pressable onPress={onPress} disabled={disabled} accessibilityRole="button"
      style={[{ minHeight: s(48), borderRadius: 999, paddingHorizontal: s(24), alignItems: 'center', justifyContent: 'center',
        backgroundColor: bg, borderWidth: kind === 'outline' ? 2 : 0, borderColor: C.ink, opacity: disabled ? 0.4 : 1 }, style]}>
      <Text style={{ color: fg, fontWeight: '700', fontSize: s(16) }}>{label}</Text>
    </Pressable>
  );
}

export const Pill = ({ text, bg = C.white }: { text: string; bg?: string }) => {
  const s = useScale();
  return (
    <View style={{ backgroundColor: bg, borderRadius: 999, paddingVertical: s(8), paddingHorizontal: s(14) }}>
      <Text style={{ fontWeight: '700', fontSize: s(14) }}>{text}</Text>
    </View>
  );
};
