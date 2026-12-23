import { type ReactNode } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Palette, Spacing, Typography } from '@/constants/theme';

export interface ScreenHeaderProps {
  title: string;
  eyebrow?: string;
  subtitle?: string;
  rightSlot?: ReactNode;
}

export function ScreenHeader({ title, eyebrow, subtitle, rightSlot }: ScreenHeaderProps) {
  return (
    <View style={styles.container}>
      <View style={styles.row}>
        <View style={styles.titleBlock}>
          {eyebrow ? <Text style={Typography.eyebrow}>{eyebrow}</Text> : null}
          <Text style={Typography.display}>{title}</Text>
        </View>
        {rightSlot ? <View style={styles.rightSlot}>{rightSlot}</View> : null}
      </View>
      {subtitle ? <Text style={styles.subtitle}>{subtitle}</Text> : null}
      <View style={styles.divider} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    gap: Spacing.two,
  },
  row: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'space-between',
    gap: Spacing.three,
  },
  titleBlock: {
    flex: 1,
    gap: Spacing.one,
  },
  rightSlot: {
    paddingBottom: Spacing.one,
  },
  subtitle: {
    ...Typography.body,
    marginTop: Spacing.half,
  },
  divider: {
    height: StyleSheet.hairlineWidth,
    backgroundColor: Palette.borderStrong,
    marginTop: Spacing.two,
  },
});
