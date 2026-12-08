import React from 'react';
import { View } from 'react-native';
import { Tabs } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { C } from '../../constants/theme';

const icon = (name: React.ComponentProps<typeof Ionicons>['name']) =>
  ({ focused }: { focused: boolean }) => (
    <View style={{ width: 48, height: 48, borderRadius: 24, backgroundColor: focused ? C.gray : 'transparent',
      alignItems: 'center', justifyContent: 'center' }}>
      <Ionicons name={name} size={24} color={focused ? C.ink : C.white} />
    </View>
  );

export default function Layout() {
  return (
    <Tabs screenOptions={{
        headerShown: false, tabBarShowLabel: false,
        tabBarStyle: { position: 'absolute', left: 20, right: 20, bottom: 20, height: 68, borderRadius: 34,
          backgroundColor: C.ink, borderTopWidth: 0, paddingTop: 10 },
      }}>
        <Tabs.Screen name="index" options={{ title: 'Home', tabBarIcon: icon('home') }} />
        <Tabs.Screen name="detect" options={{ title: 'Detect', tabBarIcon: icon('pulse') }} />
        <Tabs.Screen name="machines" options={{ title: 'Machines', tabBarIcon: icon('git-network') }} />
        <Tabs.Screen name="records" options={{ title: 'Records', tabBarIcon: icon('folder-open') }} />
    </Tabs>
  );
}
