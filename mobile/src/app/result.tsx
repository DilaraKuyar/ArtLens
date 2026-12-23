import { useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Image,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

import { MuseumButton } from '@/components/museum/button';
import { MuseumCard } from '@/components/museum/card';
import { ScreenHeader } from '@/components/museum/screen-header';
import { getStyleKnowledge } from '@/contents/style-knowledge';
import { Palette, Radii, Spacing, Typography } from '@/constants/theme';
import { getAnalysisSession } from '@/services/analysis-session';
import { type AnalyzeResponse, type DipMode, type PredictionItem } from '@/services/api';
import { getHistoryRecordById, type HistoryRecord } from '@/services/history-storage';

const DIP_MODE_LABELS: Record<DipMode, string> = {
  auto: 'Automatic',
  full: 'Full (Experimental)',
  off: 'Original (DIP Off)',
};

function toPercent(value: number): number {
  const clamped = Math.max(0, Math.min(1, value));
  return Math.round(clamped * 100);
}

function formatStyleName(name: string): string {
  return name.replace(/_/g, ' ');
}

function StylePredictionRow({
  item,
  isTop,
  onPress,
}: {
  item: PredictionItem;
  isTop: boolean;
  onPress?: () => void;
}) {
  const percent = toPercent(item.confidence);
  const hasGuide = Boolean(getStyleKnowledge(item.name));

  return (
    <Pressable
      onPress={hasGuide ? onPress : undefined}
      disabled={!hasGuide}
      accessibilityRole={hasGuide ? 'button' : undefined}
      style={({ pressed }) => [
        styles.predictionRow,
        hasGuide && pressed && styles.predictionPressed,
      ]}
    >
      <View style={styles.predictionHeader}>
        <Text
          style={[styles.predictionName, isTop && styles.predictionNameTop]}
          numberOfLines={2}
        >
          {formatStyleName(item.name)}
        </Text>
        <View style={styles.predictionRight}>
          <Text style={[styles.predictionPercent, isTop && styles.predictionPercentTop]}>
            {percent}%
          </Text>
          {hasGuide && <Text style={styles.predictionArrow}>→</Text>}
        </View>
      </View>
      <View style={styles.progressTrack}>
        <View
          style={[
            styles.progressFill,
            isTop ? styles.progressFillPrimary : styles.progressFillSecondary,
            { width: `${percent}%` },
          ]}
        />
      </View>
    </Pressable>
  );
}

function MetadataRow({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.metadataRow}>
      <Text style={styles.metadataLabel}>{label}</Text>
      <Text style={styles.metadataValue}>{value}</Text>
    </View>
  );
}

function CataloguedArtworkSection({ result }: { result: AnalyzeResponse }) {
  const { match, match_error: matchError, metadata_error: metadataError } = result;
  const similarity =
    typeof match?.similarity === 'number' ? toPercent(match.similarity) : null;

  return (
    <MuseumCard style={styles.sectionCard}>
      <View style={styles.sectionHeaderRow}>
        <Text style={Typography.eyebrow}>Catalogued Record</Text>
        {match?.found && similarity !== null && (
          <View style={styles.similarityPill}>
            <Text style={styles.similarityText}>{similarity}% match</Text>
          </View>
        )}
      </View>

      {matchError ? (
        <View style={styles.stateBlock}>
          <Text style={styles.stateTitle}>Artwork Matching Unavailable</Text>
          <Text style={Typography.caption}>{matchError}</Text>
        </View>
      ) : metadataError ? (
        <View style={styles.stateBlock}>
          <Text style={styles.stateTitle}>Artwork Metadata Unavailable</Text>
          <Text style={Typography.caption}>{metadataError}</Text>
        </View>
      ) : match?.found ? (
        <View style={styles.matchContent}>
          <Text style={styles.artworkTitle}>
            {match.title || 'Untitled Artwork'}
          </Text>

          {(match.artist || match.year || match.style || match.genre) && (
            <View style={styles.metadataList}>
              {match.artist && <MetadataRow label="Artist" value={match.artist} />}
              {match.year && <MetadataRow label="Year" value={match.year} />}
              {match.style && (
                <MetadataRow
                  label="Catalogued Movement"
                  value={formatStyleName(match.style)}
                />
              )}
              {match.genre && <MetadataRow label="Genre" value={match.genre} />}
            </View>
          )}
        </View>
      ) : (
        <View style={styles.stateBlock}>
          <Text style={styles.stateTitle}>Not Found in Collection</Text>
          <Text style={Typography.caption}>
            No matching artwork was identified in the WikiArt dataset above the similarity threshold.
          </Text>
        </View>
      )}
    </MuseumCard>
  );
}

function StylePredictionsSection({
  result,
  onExploreStyle,
}: {
  result: AnalyzeResponse;
  onExploreStyle: (styleName: string, confidencePercent: number, confident: boolean) => void;
}) {
  const stylesList = result.styles ?? [];
  const isLowConfidence =
    stylesList.length > 0 &&
    (result.style_confident === false || Boolean(result.style_warning));
  const topStyle = stylesList[0];
  const topHasGuide = Boolean(topStyle && getStyleKnowledge(topStyle.name));

  return (
    <MuseumCard style={styles.sectionCard}>
      <View style={styles.sectionHeaderBlock}>
        <Text style={Typography.eyebrow}>Model Prediction</Text>
        <Text style={styles.sectionHeading}>Art Movement</Text>
      </View>

      {isLowConfidence && (
        <View style={styles.warningBanner}>
          <Text style={styles.warningTitle}>Low Confidence Prediction</Text>
          <Text style={styles.warningBody}>
            {result.style_warning ||
              'The model is uncertain about this artwork. Closest style matches are shown below.'}
          </Text>
        </View>
      )}

      {stylesList.length > 0 ? (
        <View style={styles.predictionsList}>
          {stylesList.slice(0, 3).map((styleItem, index) => (
            <StylePredictionRow
              key={`${styleItem.name}-${index}`}
              item={styleItem}
              isTop={index === 0}
              onPress={() =>
                onExploreStyle(
                  styleItem.name,
                  toPercent(styleItem.confidence),
                  !isLowConfidence
                )
              }
            />
          ))}
        </View>
      ) : (
        <Text style={Typography.caption}>No style predictions available.</Text>
      )}

      {topStyle && topHasGuide && (
        <MuseumButton
          label={`Explore ${formatStyleName(topStyle.name)}`}
          variant="secondary"
          onPress={() =>
            onExploreStyle(
              topStyle.name,
              toPercent(topStyle.confidence),
              !isLowConfidence
            )
          }
          style={styles.exploreButton}
        />
      )}
    </MuseumCard>
  );
}

function ImageProcessingComparisonSection({
  originalUri,
  dipMode,
  result,
}: {
  originalUri: string | null;
  dipMode: DipMode;
  result: AnalyzeResponse;
}) {
  const [expanded, setExpanded] = useState(false);
  const processed = result.processed_image;
  const processedUri = processed?.base64
    ? `data:${processed.mime_type};base64,${processed.base64}`
    : null;

  return (
    <MuseumCard tone="muted" style={styles.sectionCard}>
      <Pressable
        onPress={() => setExpanded((prev) => !prev)}
        accessibilityRole="button"
        accessibilityState={{ expanded }}
        style={styles.collapsibleHeader}
      >
        <View style={styles.sectionHeaderBlock}>
          <Text style={Typography.eyebrow}>Image Processing</Text>
          <Text style={styles.comparisonSubtitle}>
            Mode: {DIP_MODE_LABELS[dipMode]}
          </Text>
        </View>
        <Text style={styles.expandToggleText}>{expanded ? 'Hide' : 'Compare'}</Text>
      </Pressable>

      {expanded && (
        <View style={styles.comparisonBody}>
          {dipMode === 'auto' && (
            <Text style={Typography.caption}>
              Automatic mode may leave an already clean image unchanged.
            </Text>
          )}

          {originalUri && (
            <View style={styles.comparisonFrame}>
              <Text style={Typography.eyebrow}>Original</Text>
              <Image
                source={{ uri: originalUri }}
                style={styles.comparisonImage}
                accessibilityLabel="Original uploaded artwork"
              />
            </View>
          )}

          <View style={styles.comparisonFrame}>
            <Text style={Typography.eyebrow}>Processed</Text>
            {processedUri ? (
              <Image
                source={{ uri: processedUri }}
                style={styles.comparisonImage}
                accessibilityLabel="Processed artwork preview"
              />
            ) : (
              <Text style={Typography.caption}>
                Processed image preview is not available for this analysis.
              </Text>
            )}
          </View>
        </View>
      )}
    </MuseumCard>
  );
}

export default function ResultScreen() {
  const router = useRouter();
  const {
    historyId,
    imageUri: paramImageUri,
    result: paramResult,
  } = useLocalSearchParams<{
    historyId?: string;
    imageUri?: string;
    result?: string;
  }>();

  const isHistoryMode = typeof historyId === 'string' && historyId.length > 0;
  const [historyRecord, setHistoryRecord] = useState<HistoryRecord | null>(null);
  const [isLoadingHistory, setIsLoadingHistory] = useState(isHistoryMode);

  useEffect(() => {
    if (!isHistoryMode) {
      setIsLoadingHistory(false);
      return;
    }

    let active = true;
    setIsLoadingHistory(true);
    getHistoryRecordById(historyId)
      .then((found) => {
        if (active) {
          setHistoryRecord(found);
          setIsLoadingHistory(false);
        }
      })
      .catch(() => {
        if (active) {
          setHistoryRecord(null);
          setIsLoadingHistory(false);
        }
      });

    return () => {
      active = false;
    };
  }, [historyId, isHistoryMode]);

  let parsedResult: AnalyzeResponse | null = null;
  let resolvedImageUri: string | null = null;
  let resolvedDipMode: DipMode = 'auto';

  if (isHistoryMode) {
    parsedResult = historyRecord?.result ?? null;
    resolvedImageUri = null;
    resolvedDipMode = historyRecord?.dipMode ?? 'auto';
  } else {
    const session = getAnalysisSession();
    parsedResult = session?.result ?? null;
    resolvedImageUri = session?.imageUri ?? null;
    resolvedDipMode = session?.dipMode ?? 'auto';

    if (!parsedResult && typeof paramResult === 'string') {
      try {
        parsedResult = JSON.parse(paramResult) as AnalyzeResponse;
      } catch {
        parsedResult = null;
      }
    }
    if (
      !resolvedImageUri &&
      typeof paramImageUri === 'string' &&
      paramImageUri.length > 0
    ) {
      resolvedImageUri = paramImageUri;
    }
  }

  const handleBack = () => {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.replace('/');
    }
  };

  if (isLoadingHistory) {
    return (
      <SafeAreaView style={styles.container}>
        <StatusBar style="light" />
        <View style={styles.emptyContainer}>
          <ActivityIndicator size="small" color={Palette.accent} />
        </View>
      </SafeAreaView>
    );
  }

  if (!parsedResult) {
    return (
      <SafeAreaView style={styles.container}>
        <StatusBar style="light" />
        <View style={styles.emptyContainer}>
          <ScreenHeader
            eyebrow="Exhibition Label"
            title="Artwork Analysis"
          />
          <MuseumCard tone="muted" style={styles.stateBlock}>
            <Text style={styles.stateTitle}>Results Unavailable</Text>
            <Text style={Typography.caption}>
              No valid analysis data was provided. Please scan or select an artwork to begin.
            </Text>
          </MuseumCard>
          <MuseumButton
            label="Analyze Another Artwork"
            variant="primary"
            onPress={() => router.replace('/')}
          />
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="light" />
      <ScrollView
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
      >
        <ScreenHeader
          eyebrow="Exhibition Label"
          title="Artwork Analysis"
          rightSlot={
            <Pressable
              onPress={handleBack}
              accessibilityRole="button"
              accessibilityLabel="Go back"
              style={({ pressed }) => [
                styles.backPill,
                pressed && styles.backPillPressed,
              ]}
            >
              <Text style={styles.backPillText}>Back</Text>
            </Pressable>
          }
        />

        {resolvedImageUri ? (
          <View style={styles.artworkMat}>
            <Image
              source={{ uri: resolvedImageUri }}
              style={styles.artworkImage}
              accessibilityLabel="Analyzed artwork"
            />
          </View>
        ) : isHistoryMode ? (
          <MuseumCard tone="muted" style={styles.historyNoticeCard}>
            <Text style={Typography.eyebrow}>Saved Record</Text>
            <Text style={Typography.caption}>
              Original photographs and processed image previews are not stored in local history.
            </Text>
          </MuseumCard>
        ) : null}

        <CataloguedArtworkSection result={parsedResult} />

        <StylePredictionsSection
          result={parsedResult}
          onExploreStyle={(styleName, confidencePercent, confident) =>
            router.push({
              pathname: '/movement',
              params: {
                styleKey: styleName,
                source: 'predicted',
                confident: String(confident),
                confidence: String(confidencePercent),
              },
            })
          }
        />

        <ImageProcessingComparisonSection
          originalUri={resolvedImageUri}
          dipMode={resolvedDipMode}
          result={parsedResult}
        />

        <View style={styles.footerAction}>
          <MuseumButton
            label="Analyze Another Artwork"
            variant="primary"
            onPress={() => router.replace('/')}
          />
        </View>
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
    paddingHorizontal: Spacing.four,
    paddingTop: Spacing.three,
    paddingBottom: Spacing.five,
    gap: Spacing.four,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    paddingHorizontal: Spacing.four,
    gap: Spacing.four,
  },
  backPill: {
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.borderStrong,
    paddingVertical: 8,
    paddingHorizontal: 14,
    borderRadius: Radii.pill,
  },
  backPillPressed: {
    opacity: 0.72,
  },
  backPillText: {
    ...Typography.button,
    fontSize: 13,
    color: Palette.ink,
  },
  artworkMat: {
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.border,
    borderRadius: Radii.lg,
    padding: Spacing.three,
    alignItems: 'center',
    justifyContent: 'center',
  },
  artworkImage: {
    width: '100%',
    height: 300,
    borderRadius: Radii.sm,
    resizeMode: 'contain',
  },
  historyNoticeCard: {
    gap: 4,
    padding: 14,
  },
  sectionCard: {
    gap: Spacing.three,
    padding: 20,
  },
  sectionHeaderRow: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: Spacing.two,
  },
  sectionHeaderBlock: {
    gap: Spacing.one,
  },
  sectionHeading: {
    ...Typography.heading,
    fontSize: 22,
  },
  similarityPill: {
    backgroundColor: Palette.accentSoft,
    borderWidth: 1,
    borderColor: Palette.accent,
    paddingVertical: 4,
    paddingHorizontal: 10,
    borderRadius: Radii.pill,
  },
  similarityText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 12,
    fontWeight: '600',
    color: Palette.accent,
  },
  matchContent: {
    gap: Spacing.three,
  },
  artworkTitle: {
    ...Typography.heading,
    fontSize: 24,
    lineHeight: 31,
  },
  metadataList: {
    borderTopWidth: StyleSheet.hairlineWidth,
    borderTopColor: Palette.borderStrong,
    paddingTop: Spacing.three,
    gap: 10,
  },
  metadataRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    gap: Spacing.three,
  },
  metadataLabel: {
    ...Typography.caption,
    color: Palette.inkMuted,
  },
  metadataValue: {
    fontFamily: Typography.body.fontFamily,
    fontSize: 14,
    fontWeight: '600',
    color: Palette.ink,
    flex: 1,
    textAlign: 'right',
  },
  stateBlock: {
    gap: Spacing.one,
  },
  stateTitle: {
    ...Typography.heading,
    fontSize: 19,
  },
  warningBanner: {
    backgroundColor: Palette.accentSoft,
    borderWidth: 1,
    borderColor: Palette.accent,
    borderRadius: Radii.md,
    padding: 12,
    gap: 4,
  },
  warningTitle: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    fontWeight: '600',
    color: Palette.accent,
  },
  warningBody: {
    ...Typography.caption,
    color: Palette.ink,
  },
  predictionsList: {
    gap: 14,
  },
  predictionRow: {
    gap: 7,
    paddingVertical: 2,
  },
  predictionPressed: {
    opacity: 0.72,
  },
  predictionRight: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  predictionArrow: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    color: Palette.accent,
  },
  exploreButton: {
    marginTop: Spacing.one,
    minHeight: 46,
    paddingVertical: 11,
  },
  predictionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'baseline',
    gap: Spacing.two,
  },
  predictionName: {
    fontFamily: Typography.body.fontFamily,
    fontSize: 15,
    fontWeight: '500',
    color: Palette.inkSecondary,
    flex: 1,
  },
  predictionNameTop: {
    fontWeight: '600',
    color: Palette.ink,
  },
  predictionPercent: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 14,
    fontWeight: '600',
    color: Palette.inkMuted,
  },
  predictionPercentTop: {
    color: Palette.accent,
  },
  progressTrack: {
    height: 6,
    backgroundColor: Palette.surfaceMuted,
    borderRadius: Radii.pill,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    borderRadius: Radii.pill,
  },
  progressFillPrimary: {
    backgroundColor: Palette.accent,
  },
  progressFillSecondary: {
    backgroundColor: Palette.inkMuted,
  },
  collapsibleHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: Spacing.two,
  },
  comparisonSubtitle: {
    fontFamily: Typography.body.fontFamily,
    fontSize: 14,
    fontWeight: '500',
    color: Palette.ink,
  },
  expandToggleText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    fontWeight: '600',
    color: Palette.accent,
  },
  comparisonBody: {
    gap: Spacing.three,
    borderTopWidth: StyleSheet.hairlineWidth,
    borderTopColor: Palette.borderStrong,
    paddingTop: Spacing.three,
  },
  comparisonFrame: {
    gap: Spacing.two,
  },
  comparisonImage: {
    width: '100%',
    height: 220,
    borderRadius: Radii.sm,
    backgroundColor: Palette.canvas,
    resizeMode: 'contain',
  },
  footerAction: {
    marginTop: Spacing.one,
  },
});
