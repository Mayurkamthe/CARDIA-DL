import React from 'react';
import Svg, { Path } from 'react-native-svg';
import { C } from '../constants/theme';

export function CardiaMark({ size = 42 }: { size?: number }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 100 100" accessibilityLabel="CARDIA heart monitor logo">
      <Path
        d="M67 18 C57 9 44 7 32 12 C16 19 7 34 7 50 C7 66 16 81 32 88 C44 93 57 91 67 82"
        fill="none"
        stroke={C.red}
        strokeWidth={10}
        strokeLinecap="round"
      />
      <Path
        d="M32 50 H43 L50 32 L60 69 L68 50 H91"
        fill="none"
        stroke={C.red}
        strokeWidth={8}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </Svg>
  );
}
