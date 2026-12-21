import { ActivityIndicator, StyleSheet, Text, View } from 'react-native';

import { Palette, Spacing, Typography } from '@/constants/theme';

import { MuseumCard } from './card';

export interface AnalysisLoadingStateProps {
  title?: string;
  detail?: string;
}

export function AnalysisLoadingState({
  title = 'Analyzing artwork',
  detail = 'Examining style and searching the collection…',
}: AnalysisLoadingStateProps) {
  return (
    <MuseumCard tone="muted" style={styles.container}>
      <ActivityIndicator size="small" color={Palette.accent} />
      <View style={styles.textBlock}>
        <Text style={styles.title}>{title}</Text>
        <Text style={Typography.caption}>{detail}</Text>
      </View>
    </MuseumCard>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.three,
    paddingVertical: 14,
  },
  textBlock: {
    flex: 1,
    gap: 2,
  },
  title: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 14,
    fontWeight: '600',
    color: Palette.ink,
  },
});
