import React from 'react';
import { Stack } from 'expo-router';
import { AppProvider } from '../state/AppContext';

export default function RootLayout() {
  return (
    <AppProvider>
      <Stack screenOptions={{ headerShown: false }}>
        <Stack.Screen name="index" />
        <Stack.Screen name="tabs" />
        <Stack.Screen name="results" />
        <Stack.Screen name="step" />
      </Stack>
    </AppProvider>
  );
}
