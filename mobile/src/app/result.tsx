import { Image, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { AnalyzeResponse, PredictionItem } from '../services/api';

function toPercent(value: number): number {
  const clamped = Math.max(0, Math.min(1, value));
  return Math.round(clamped * 100);
}

function PredictionRow({ item }: { item: PredictionItem }) {
  const percent = toPercent(item.confidence);

  return (
    <View style={styles.predictionRow}>
      <View style={styles.predictionHeader}>
        <Text style={styles.predictionName}>{item.name}</Text>
        <Text style={styles.predictionPercent}>{percent}%</Text>
      </View>
      <View style={styles.progressTrack}>
        <View style={[styles.progressFill, { width: `${percent}%` }]} />
      </View>
    </View>
  );
}

export default function ResultScreen() {
  const router = useRouter();
  const { imageUri, result } = useLocalSearchParams<{
    imageUri?: string;
    result?: string;
  }>();

  let parsedResult: AnalyzeResponse | null = null;
  if (typeof result === 'string') {
    try {
      parsedResult = JSON.parse(result) as AnalyzeResponse;
    } catch {
      parsedResult = null;
    }
  }

  const handleBack = () => {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.replace('/');
    }
  };

  if (!parsedResult) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.emptyContainer}>
          <Text style={styles.title}>Analysis Results</Text>
          <View style={styles.card}>
            <Text style={styles.emptyText}>
              No valid analysis results were found. Please try analyzing an artwork again.
            </Text>
          </View>
          <Pressable style={styles.primaryButton} onPress={() => router.replace('/')}>
            <Text style={styles.primaryButtonText}>Analyze Another Artwork</Text>
          </Pressable>
        </View>
      </SafeAreaView>
    );
  }

  const matchSimilarity =
    typeof parsedResult.match?.similarity === 'number'
      ? toPercent(parsedResult.match.similarity)
      : null;

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        <View style={styles.header}>
          <Pressable style={styles.backButton} onPress={handleBack}>
            <Text style={styles.backButtonText}>Back</Text>
          </Pressable>
          {parsedResult.mock && (
            <View style={styles.mockBadge}>
              <Text style={styles.mockBadgeText}>Mock Analysis</Text>
            </View>
          )}
        </View>

        <Text style={styles.title}>Analysis Results</Text>

        {typeof imageUri === 'string' && imageUri.length > 0 && (
          <Image source={{ uri: imageUri }} style={styles.preview} />
        )}

        <View style={styles.card}>
          <Text style={styles.cardTitle}>Art Style</Text>
          {parsedResult.styles && parsedResult.styles.length > 0 ? (
            parsedResult.styles.map((styleItem, index) => (
              <PredictionRow key={`${styleItem.name}-${index}`} item={styleItem} />
            ))
          ) : (
            <Text style={styles.emptyText}>No style predictions available.</Text>
          )}
        </View>

        <View style={styles.card}>
          <Text style={styles.cardTitle}>Artist</Text>
          {parsedResult.artists && parsedResult.artists.length > 0 ? (
            parsedResult.artists.map((artistItem, index) => (
              <PredictionRow key={`${artistItem.name}-${index}`} item={artistItem} />
            ))
          ) : (
            <Text style={styles.emptyText}>No artist predictions available.</Text>
          )}
        </View>

        <View style={styles.card}>
          <Text style={styles.cardTitle}>Artwork Match</Text>
          {parsedResult.match?.found ? (
            <View style={styles.matchContent}>
              <View style={styles.predictionRow}>
                <View style={styles.predictionHeader}>
                  <Text style={styles.predictionName}>
                    {parsedResult.match.title || 'Matched Artwork'}
                  </Text>
                  {matchSimilarity !== null && (
                    <Text style={styles.predictionPercent}>{matchSimilarity}%</Text>
                  )}
                </View>
                {matchSimilarity !== null && (
                  <View style={styles.progressTrack}>
                    <View
                      style={[styles.progressFill, { width: `${matchSimilarity}%` }]}
                    />
                  </View>
                )}
              </View>

              {(parsedResult.match.artist ||
                parsedResult.match.style ||
                parsedResult.match.genre ||
                parsedResult.match.year) && (
                <View style={styles.metadataList}>
                  {parsedResult.match.artist && (
                    <View style={styles.metadataRow}>
                      <Text style={styles.metadataLabel}>Artist</Text>
                      <Text style={styles.metadataValue}>{parsedResult.match.artist}</Text>
                    </View>
                  )}
                  {parsedResult.match.style && (
                    <View style={styles.metadataRow}>
                      <Text style={styles.metadataLabel}>Style</Text>
                      <Text style={styles.metadataValue}>{parsedResult.match.style}</Text>
                    </View>
                  )}
                  {parsedResult.match.genre && (
                    <View style={styles.metadataRow}>
                      <Text style={styles.metadataLabel}>Genre</Text>
                      <Text style={styles.metadataValue}>{parsedResult.match.genre}</Text>
                    </View>
                  )}
                  {parsedResult.match.year && (
                    <View style={styles.metadataRow}>
                      <Text style={styles.metadataLabel}>Year</Text>
                      <Text style={styles.metadataValue}>{parsedResult.match.year}</Text>
                    </View>
                  )}
                </View>
              )}
            </View>
          ) : (
            <View style={styles.noMatchContainer}>
              <Text style={styles.noMatchTitle}>No Match Found</Text>
              <Text style={styles.emptyText}>
                No matching artwork was found in the database.
              </Text>
            </View>
          )}
        </View>

        <Pressable style={styles.primaryButton} onPress={() => router.replace('/')}>
          <Text style={styles.primaryButtonText}>Analyze Another Artwork</Text>
        </Pressable>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F2EB',
  },
  scrollContent: {
    padding: 24,
    gap: 16,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    padding: 24,
    gap: 16,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  backButton: {
    borderWidth: 1,
    borderColor: '#222222',
    paddingVertical: 8,
    paddingHorizontal: 14,
    borderRadius: 8,
  },
  backButtonText: {
    color: '#222222',
    fontSize: 14,
    fontWeight: '600',
  },
  mockBadge: {
    backgroundColor: '#E6DFD1',
    paddingVertical: 6,
    paddingHorizontal: 12,
    borderRadius: 999,
  },
  mockBadgeText: {
    color: '#5C5346',
    fontSize: 12,
    fontWeight: '600',
  },
  title: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#222222',
  },
  preview: {
    width: '100%',
    height: 250,
    borderRadius: 12,
    resizeMode: 'contain',
    backgroundColor: '#EBE6DC',
  },
  card: {
    backgroundColor: '#FFFFFF',
    borderRadius: 12,
    padding: 18,
    gap: 12,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#222222',
  },
  predictionRow: {
    gap: 6,
  },
  predictionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  predictionName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#222222',
    flex: 1,
    paddingRight: 8,
  },
  predictionPercent: {
    fontSize: 15,
    fontWeight: '600',
    color: '#666666',
  },
  progressTrack: {
    height: 8,
    backgroundColor: '#ECE8E0',
    borderRadius: 999,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#222222',
    borderRadius: 999,
  },
  emptyText: {
    fontSize: 15,
    color: '#666666',
  },
  noMatchContainer: {
    gap: 4,
  },
  noMatchTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#222222',
  },
  matchContent: {
    gap: 14,
  },
  metadataList: {
    borderTopWidth: 1,
    borderTopColor: '#ECE8E0',
    paddingTop: 12,
    gap: 8,
  },
  metadataRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    gap: 12,
  },
  metadataLabel: {
    fontSize: 14,
    color: '#666666',
  },
  metadataValue: {
    fontSize: 14,
    fontWeight: '600',
    color: '#222222',
    flexShrink: 1,
    textAlign: 'right',
  },
  primaryButton: {
    backgroundColor: '#222222',
    padding: 18,
    borderRadius: 12,
    alignItems: 'center',
    marginTop: 4,
  },
  primaryButtonText: {
    color: '#FFFFFF',
    fontSize: 16,
    fontWeight: '600',
  },
});
