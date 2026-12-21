import { useCallback, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useFocusEffect, useRouter } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

import { MuseumButton } from '@/components/museum/button';
import { MuseumCard } from '@/components/museum/card';
import { ScreenHeader } from '@/components/museum/screen-header';
import { Palette, Radii, Spacing, Typography } from '@/constants/theme';
import {
  clearAllHistory,
  deleteHistoryRecord,
  loadHistory,
  type HistoryRecord,
} from '@/services/history-storage';

function formatStyleName(name: string): string {
  return name.replace(/_/g, ' ');
}

function formatDate(iso: string): string {
  try {
    const date = new Date(iso);
    return date.toLocaleDateString(undefined, {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return iso;
  }
}

function getMatchStatusLabel(record: HistoryRecord): {
  label: string;
  matched: boolean;
} {
  if (record.result.match_error) {
    return { label: 'Matching Unavailable', matched: false };
  }
  if (record.result.match?.found) {
    return { label: 'Matched', matched: true };
  }
  return { label: 'No Match', matched: false };
}

export default function HistoryScreen() {
  const router = useRouter();
  const [records, setRecords] = useState<HistoryRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  const refresh = useCallback(async () => {
    setIsLoading(true);
    const items = await loadHistory();
    setRecords(items);
    setIsLoading(false);
  }, []);

  useFocusEffect(
    useCallback(() => {
      refresh();
    }, [refresh])
  );

  const handleBack = () => {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.replace('/');
    }
  };

  const handleDelete = async (id: string) => {
    const updated = await deleteHistoryRecord(id);
    setRecords(updated);
  };

  const handleClearAll = () => {
    Alert.alert(
      'Clear Analysis History',
      'Remove all saved artwork analyses from this device?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Clear All',
          style: 'destructive',
          onPress: async () => {
            await clearAllHistory();
            setRecords([]);
          },
        },
      ]
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="light" />
      <ScrollView
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
      >
        <ScreenHeader
          eyebrow="Local Archive"
          title="History"
          subtitle="Saved artwork analyses stored privately on this device."
          rightSlot={
            <Pressable
              onPress={handleBack}
              accessibilityRole="button"
              style={({ pressed }) => [styles.pillButton, pressed && styles.pressed]}
            >
              <Text style={styles.pillText}>Back</Text>
            </Pressable>
          }
        />

        {isLoading ? (
          <View style={styles.loadingBox}>
            <ActivityIndicator size="small" color={Palette.accent} />
          </View>
        ) : records.length === 0 ? (
          <MuseumCard tone="muted" style={styles.emptyCard}>
            <Text style={styles.emptyTitle}>No Saved Analyses</Text>
            <Text style={Typography.body}>
              Completed artwork analyses will appear here automatically so you can revisit them anytime.
            </Text>
            <MuseumButton
              label="Scan an Artwork"
              variant="primary"
              onPress={() => router.replace('/')}
              style={styles.emptyButton}
            />
          </MuseumCard>
        ) : (
          <>
            <View style={styles.listHeader}>
              <Text style={Typography.caption}>
                {records.length} {records.length === 1 ? 'record' : 'records'}
              </Text>
              <Pressable
                onPress={handleClearAll}
                accessibilityRole="button"
                style={({ pressed }) => [pressed && styles.pressed]}
              >
                <Text style={styles.clearAllText}>Clear All</Text>
              </Pressable>
            </View>

            <View style={styles.recordsList}>
              {records.map((record) => {
                const topStyle = record.result.styles[0];
                const topPercent = topStyle
                  ? Math.round(Math.max(0, Math.min(1, topStyle.confidence)) * 100)
                  : null;
                const status = getMatchStatusLabel(record);
                const artworkTitle = record.result.match?.found
                  ? record.result.match.title || 'Untitled Artwork'
                  : 'Unmatched Artwork';
                const artworkArtist = record.result.match?.found
                  ? record.result.match.artist
                  : null;

                return (
                  <MuseumCard key={record.id} style={styles.recordCard}>
                    <Pressable
                      onPress={() =>
                        router.push({
                          pathname: '/result',
                          params: { historyId: record.id },
                        })
                      }
                      accessibilityRole="button"
                      style={({ pressed }) => [
                        styles.recordBody,
                        pressed && styles.pressed,
                      ]}
                    >
                      <View style={styles.recordTopRow}>
                        <Text style={styles.recordDate}>
                          {formatDate(record.analyzedAt)}
                        </Text>
                        <View
                          style={[
                            styles.statusPill,
                            status.matched && styles.statusPillMatched,
                          ]}
                        >
                          <Text
                            style={[
                              styles.statusText,
                              status.matched && styles.statusTextMatched,
                            ]}
                          >
                            {status.label}
                          </Text>
                        </View>
                      </View>

                      <Text style={styles.recordTitle} numberOfLines={2}>
                        {artworkTitle}
                      </Text>

                      {artworkArtist && (
                        <Text style={styles.recordArtist} numberOfLines={1}>
                          {artworkArtist}
                        </Text>
                      )}

                      {topStyle && (
                        <View style={styles.styleRow}>
                          <Text style={styles.styleName} numberOfLines={1}>
                            {formatStyleName(topStyle.name)}
                          </Text>
                          {topPercent !== null && (
                            <Text style={styles.stylePercent}>{topPercent}%</Text>
                          )}
                        </View>
                      )}
                    </Pressable>

                    <View style={styles.recordFooter}>
                      <Text style={styles.openHint}>View Details →</Text>
                      <Pressable
                        onPress={() => handleDelete(record.id)}
                        accessibilityRole="button"
                        accessibilityLabel={`Delete ${artworkTitle}`}
                        style={({ pressed }) => [
                          styles.deleteButton,
                          pressed && styles.pressed,
                        ]}
                      >
                        <Text style={styles.deleteText}>Delete</Text>
                      </Pressable>
                    </View>
                  </MuseumCard>
                );
              })}
            </View>
          </>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Palette.canvas,
  },
  scrollContent: {
    flexGrow: 1,
    paddingHorizontal: Spacing.four,
    paddingTop: Spacing.three,
    paddingBottom: Spacing.five,
    gap: Spacing.four,
  },
  pillButton: {
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.borderStrong,
    paddingVertical: 8,
    paddingHorizontal: 14,
    borderRadius: Radii.pill,
  },
  pillText: {
    ...Typography.button,
    fontSize: 13,
    color: Palette.ink,
  },
  pressed: {
    opacity: 0.72,
  },
  loadingBox: {
    paddingVertical: Spacing.six,
    alignItems: 'center',
  },
  emptyCard: {
    gap: Spacing.three,
    padding: 20,
  },
  emptyTitle: {
    ...Typography.heading,
    fontSize: 21,
  },
  emptyButton: {
    marginTop: Spacing.one,
  },
  listHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  clearAllText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    fontWeight: '600',
    color: Palette.error,
  },
  recordsList: {
    gap: Spacing.three,
  },
  recordCard: {
    padding: 18,
    gap: 12,
  },
  recordBody: {
    gap: 6,
  },
  recordTopRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    gap: Spacing.two,
  },
  recordDate: {
    ...Typography.caption,
    fontSize: 12,
    color: Palette.inkMuted,
  },
  statusPill: {
    backgroundColor: Palette.surfaceMuted,
    borderWidth: 1,
    borderColor: Palette.borderStrong,
    paddingVertical: 3,
    paddingHorizontal: 9,
    borderRadius: Radii.pill,
  },
  statusPillMatched: {
    backgroundColor: Palette.accentSoft,
    borderColor: Palette.accent,
  },
  statusText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 11,
    fontWeight: '600',
    color: Palette.inkSecondary,
  },
  statusTextMatched: {
    color: Palette.accent,
  },
  recordTitle: {
    ...Typography.heading,
    fontSize: 20,
    lineHeight: 26,
  },
  recordArtist: {
    ...Typography.body,
    fontSize: 14,
    color: Palette.inkSecondary,
  },
  styleRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'baseline',
    marginTop: 4,
  },
  styleName: {
    fontFamily: Typography.body.fontFamily,
    fontSize: 14,
    fontWeight: '500',
    color: Palette.ink,
    flex: 1,
    paddingRight: 8,
  },
  stylePercent: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    fontWeight: '600',
    color: Palette.accent,
  },
  recordFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderTopWidth: StyleSheet.hairlineWidth,
    borderTopColor: Palette.borderStrong,
    paddingTop: 10,
  },
  openHint: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 12,
    fontWeight: '600',
    color: Palette.accent,
  },
  deleteButton: {
    paddingVertical: 2,
    paddingHorizontal: 6,
  },
  deleteText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 12,
    fontWeight: '600',
    color: Palette.inkMuted,
  },
});
