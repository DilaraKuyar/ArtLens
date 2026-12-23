import { ActivityIndicator, Pressable, StyleSheet, Text, type StyleProp, type ViewStyle } from 'react-native';

import { Palette, Radii, Typography } from '@/constants/theme';

export type MuseumButtonVariant = 'primary' | 'secondary' | 'ghost';

export interface MuseumButtonProps {
  label: string;
  onPress: () => void;
  variant?: MuseumButtonVariant;
  disabled?: boolean;
  loading?: boolean;
  style?: StyleProp<ViewStyle>;
}

export function MuseumButton({
  label,
  onPress,
  variant = 'primary',
  disabled = false,
  loading = false,
  style,
}: MuseumButtonProps) {
  const isDisabled = disabled || loading;

  return (
    <Pressable
      onPress={onPress}
      disabled={isDisabled}
      accessibilityRole="button"
      accessibilityState={{ disabled: isDisabled, busy: loading }}
      style={({ pressed }) => [
        styles.base,
        variant === 'primary' && styles.primary,
        variant === 'secondary' && styles.secondary,
        variant === 'ghost' && styles.ghost,
        pressed && !isDisabled && (variant === 'primary' ? styles.primaryPressed : styles.subtlePressed),
        isDisabled && styles.disabled,
        style,
      ]}
    >
      {loading ? (
        <ActivityIndicator
          size="small"
          color={variant === 'primary' ? Palette.accentText : Palette.ink}
        />
      ) : (
        <Text
          style={[
            Typography.button,
            variant === 'primary' && styles.primaryText,
            variant === 'secondary' && styles.secondaryText,
            variant === 'ghost' && styles.ghostText,
          ]}
        >
          {label}
        </Text>
      )}
    </Pressable>
  );
}

const styles = StyleSheet.create({
  base: {
    minHeight: 52,
    paddingHorizontal: 20,
    paddingVertical: 14,
    borderRadius: Radii.md,
    alignItems: 'center',
    justifyContent: 'center',
  },
  primary: {
    backgroundColor: Palette.accent,
  },
  primaryPressed: {
    backgroundColor: Palette.accentPressed,
  },
  secondary: {
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.borderStrong,
  },
  ghost: {
    backgroundColor: 'transparent',
    minHeight: 44,
    paddingVertical: 10,
  },
  subtlePressed: {
    opacity: 0.72,
  },
  disabled: {
    opacity: 0.55,
  },
  primaryText: {
    color: Palette.accentText,
  },
  secondaryText: {
    color: Palette.ink,
  },
  ghostText: {
    color: Palette.inkSecondary,
  },
});
