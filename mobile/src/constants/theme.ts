import '@/global.css';

import { Platform } from 'react-native';

/**
 * ArtLens dark museum-gallery palette.
 * Deep charcoal canvas, elevated gallery surfaces, warm ivory typography,
 * and muted antique gold accents.
 */
export const Palette = {
  canvas: '#111312',
  surface: '#1C1E1B',
  surfaceMuted: '#171916',
  ink: '#F3EEE5',
  inkSecondary: '#A5A39A',
  inkMuted: '#7C7B73',
  accent: '#C9A66B',
  accentPressed: '#B28F55',
  accentText: '#111312',
  accentSoft: 'rgba(201, 166, 107, 0.14)',
  border: '#2B2D29',
  borderStrong: '#393B36',
  error: '#E07A74',
  errorSurface: '#241919',
  errorBorder: '#523230',
  cameraBackdrop: '#0A0B0A',
  cameraText: '#F3EEE5',
  cameraControlBg: 'rgba(17, 19, 18, 0.68)',
} as const;

export const Colors = {
  light: {
    text: Palette.ink,
    background: Palette.canvas,
    backgroundElement: Palette.surfaceMuted,
    backgroundSelected: Palette.border,
    textSecondary: Palette.inkSecondary,
  },
  dark: {
    text: '#F7F4EE',
    background: '#161513',
    backgroundElement: '#21201D',
    backgroundSelected: '#2E2C28',
    textSecondary: '#B5AFA4',
  },
} as const;

export type ThemeColor = keyof typeof Colors.light & keyof typeof Colors.dark;

export const Fonts = Platform.select({
  ios: {
    sans: 'system-ui',
    serif: 'ui-serif',
    rounded: 'ui-rounded',
    mono: 'ui-monospace',
  },
  default: {
    sans: 'normal',
    serif: 'serif',
    rounded: 'normal',
    mono: 'monospace',
  },
  web: {
    sans: 'var(--font-display)',
    serif: 'var(--font-serif)',
    rounded: 'var(--font-rounded)',
    mono: 'var(--font-mono)',
  },
})!;

export const Typography = {
  eyebrow: {
    fontFamily: Fonts.sans,
    fontSize: 11,
    fontWeight: '600' as const,
    letterSpacing: 1.8,
    textTransform: 'uppercase' as const,
    color: Palette.inkMuted,
  },
  display: {
    fontFamily: Fonts.serif,
    fontSize: 34,
    fontWeight: '500' as const,
    letterSpacing: -0.4,
    color: Palette.ink,
  },
  heading: {
    fontFamily: Fonts.serif,
    fontSize: 24,
    fontWeight: '500' as const,
    letterSpacing: -0.2,
    color: Palette.ink,
  },
  body: {
    fontFamily: Fonts.sans,
    fontSize: 15,
    lineHeight: 22,
    color: Palette.inkSecondary,
  },
  caption: {
    fontFamily: Fonts.sans,
    fontSize: 13,
    lineHeight: 18,
    color: Palette.inkMuted,
  },
  button: {
    fontFamily: Fonts.sans,
    fontSize: 15,
    fontWeight: '600' as const,
    letterSpacing: 0.2,
  },
} as const;

export const Spacing = {
  half: 2,
  one: 4,
  two: 8,
  three: 16,
  four: 24,
  five: 32,
  six: 64,
} as const;

export const Radii = {
  sm: 6,
  md: 10,
  lg: 14,
  pill: 999,
} as const;

export const BottomTabInset = Platform.select({ ios: 50, android: 80 }) ?? 0;
export const MaxContentWidth = 800;
