import { type ReactNode } from 'react';
import { StyleSheet, View, type StyleProp, type ViewStyle } from 'react-native';

import { Palette, Radii, Spacing } from '@/constants/theme';

export interface MuseumCardProps {
  children: ReactNode;
  tone?: 'default' | 'muted' | 'error';
  style?: StyleProp<ViewStyle>;
}

export function MuseumCard({ children, tone = 'default', style }: MuseumCardProps) {
  return (
    <View
      style={[
        styles.card,
        tone === 'muted' && styles.muted,
        tone === 'error' && styles.error,
        style,
      ]}
    >
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.border,
    borderRadius: Radii.lg,
    padding: Spacing.three,
  },
  muted: {
    backgroundColor: Palette.surfaceMuted,
    borderColor: Palette.border,
  },
  error: {
    backgroundColor: Palette.errorSurface,
    borderColor: Palette.errorBorder,
  },
});
