import { useWindowDimensions } from 'react-native';

export const C = {
  ink: '#111111', white: '#FFFFFF', gray: '#F2F2F2', mid: '#555555',
  red: '#D62828', green: '#17803F', diamond: '#D9D9D9',
};

export const LABEL: Record<string, string> = {
  SINGLE_PVC: 'Single PVC', COUPLET: 'Couplet', RUN: 'Run', BIGEMINY: 'Bigeminy', TRIGEMINY: 'Trigeminy',
};
export const SHAPE: Record<string, string> = {
  SINGLE_PVC: 'V', COUPLET: 'VV', RUN: 'VVV', BIGEMINY: 'VNVNV', TRIGEMINY: 'VNNVNNV',
};

export function useScale() {
  const { width } = useWindowDimensions();
  const k = Math.min(Math.max(width / 390, 0.85), 1.3);
  return (n: number) => Math.round(n * k);
}
