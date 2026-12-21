import { useRef, useState } from 'react';
import {
  Alert,
  Image,
  Linking,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { CameraView, useCameraPermissions } from 'expo-camera';
import * as ImagePicker from 'expo-image-picker';
import { useRouter } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

import { MuseumButton } from '@/components/museum/button';
import { MuseumCard } from '@/components/museum/card';
import { AnalysisLoadingState } from '@/components/museum/loading-state';
import { ScreenHeader } from '@/components/museum/screen-header';
import { Palette, Radii, Spacing, Typography } from '@/constants/theme';
import { setAnalysisSession } from '@/services/analysis-session';
import { analyzeArtwork, type DipMode } from '@/services/api';
import { saveAnalysisToHistory } from '@/services/history-storage';

const DIP_MODE_OPTIONS: { value: DipMode; label: string; description: string }[] = [
  {
    value: 'auto',
    label: 'Automatic',
    description: 'Applies DIP only when camera artifacts are detected.',
  },
  {
    value: 'full',
    label: 'Full (Experimental)',
    description: 'Applies all DIP steps. May reduce accuracy by unnecessarily altering colors.',
  },
  {
    value: 'off',
    label: 'Original',
    description: 'Skips DIP preprocessing and analyzes the original image.',
  },
];

function FrameBrackets({
  color,
  size = 22,
  thickness = 2,
}: {
  color: string;
  size?: number;
  thickness?: number;
}) {
  return (
    <>
      <View
        style={[
          styles.bracket,
          styles.bracketTL,
          { width: size, height: size, borderColor: color, borderTopWidth: thickness, borderLeftWidth: thickness },
        ]}
      />
      <View
        style={[
          styles.bracket,
          styles.bracketTR,
          { width: size, height: size, borderColor: color, borderTopWidth: thickness, borderRightWidth: thickness },
        ]}
      />
      <View
        style={[
          styles.bracket,
          styles.bracketBL,
          { width: size, height: size, borderColor: color, borderBottomWidth: thickness, borderLeftWidth: thickness },
        ]}
      />
      <View
        style={[
          styles.bracket,
          styles.bracketBR,
          { width: size, height: size, borderColor: color, borderBottomWidth: thickness, borderRightWidth: thickness },
        ]}
      />
    </>
  );
}

export default function HomeScreen() {
  const router = useRouter();
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [isCameraOpen, setIsCameraOpen] = useState(false);
  const [isCameraReady, setIsCameraReady] = useState(false);
  const [isCapturing, setIsCapturing] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [dipMode, setDipMode] = useState<DipMode>('auto');
  const [analysisError, setAnalysisError] = useState<string | null>(null);
  const [permissionDenied, setPermissionDenied] = useState(false);
  const [permission, requestPermission] = useCameraPermissions();
  const cameraRef = useRef<CameraView>(null);

  const pickImage = async () => {
    if (isAnalyzing) {
      return;
    }

    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ['images'],
      quality: 1,
    });

    if (!result.canceled) {
      setSelectedImage(result.assets[0].uri);
      setAnalysisError(null);
      setPermissionDenied(false);
      setIsCameraOpen(false);
      setIsCameraReady(false);
    }
  };

  const openCamera = async () => {
    if (isAnalyzing) {
      return;
    }

    if (!permission?.granted) {
      const result = await requestPermission();
      if (!result.granted) {
        setPermissionDenied(true);
        return;
      }
    }

    setPermissionDenied(false);
    setAnalysisError(null);
    setIsCameraReady(false);
    setIsCameraOpen(true);
  };

  const closeCamera = () => {
    setIsCameraOpen(false);
    setIsCameraReady(false);
  };

  const takePhoto = async () => {
    if (!cameraRef.current || !isCameraReady || isCapturing) {
      return;
    }

    setIsCapturing(true);
    try {
      const photo = await cameraRef.current.takePictureAsync({ quality: 1 });
      if (photo?.uri) {
        setSelectedImage(photo.uri);
        setAnalysisError(null);
        closeCamera();
      }
    } catch {
      Alert.alert('Camera Error', 'Could not capture the photo. Please try again.');
    } finally {
      setIsCapturing(false);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedImage || isAnalyzing) {
      return;
    }

    setIsAnalyzing(true);
    setAnalysisError(null);
    try {
      const result = await analyzeArtwork(selectedImage, dipMode, true);
      await saveAnalysisToHistory(result, dipMode);
      setAnalysisSession({
        imageUri: selectedImage,
        dipMode,
        result,
      });
      router.push('/result');
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : 'Could not analyze the artwork. Please try again.';
      setAnalysisError(message);
    } finally {
      setIsAnalyzing(false);
    }
  };

  if (isCameraOpen) {
    return (
      <View style={styles.cameraContainer}>
        <StatusBar style="light" />
        <CameraView
          ref={cameraRef}
          style={StyleSheet.absoluteFill}
          facing="back"
          onCameraReady={() => setIsCameraReady(true)}
        />
        <SafeAreaView style={styles.cameraOverlay}>
          <View style={styles.cameraTopBar}>
            <Text style={styles.cameraBrand}>ArtLens</Text>
            <Pressable
              style={({ pressed }) => [styles.cameraPill, pressed && styles.cameraPillPressed]}
              onPress={closeCamera}
              accessibilityRole="button"
              accessibilityLabel="Close camera"
            >
              <Text style={styles.cameraPillText}>Close</Text>
            </Pressable>
          </View>

          <View style={styles.frameContainer} pointerEvents="none">
            <View style={styles.cameraFrameGuide}>
              <FrameBrackets color="rgba(243, 238, 229, 0.9)" size={28} thickness={2.5} />
            </View>
            <Text style={styles.cameraHint}>
              {isCameraReady
                ? 'Align the painting within the frame'
                : 'Preparing camera…'}
            </Text>
          </View>

          <View style={styles.cameraBottomBar}>
            <Pressable
              style={({ pressed }) => [styles.cameraPill, pressed && styles.cameraPillPressed]}
              onPress={pickImage}
              accessibilityRole="button"
              accessibilityLabel="Choose from library"
            >
              <Text style={styles.cameraPillText}>Library</Text>
            </Pressable>

            <Pressable
              style={({ pressed }) => [
                styles.captureButton,
                (!isCameraReady || isCapturing) && styles.captureButtonDisabled,
                pressed && isCameraReady && !isCapturing && styles.captureButtonPressed,
              ]}
              onPress={takePhoto}
              disabled={!isCameraReady || isCapturing}
              accessibilityRole="button"
              accessibilityLabel="Capture artwork photo"
            >
              <View style={styles.captureButtonInner} />
            </Pressable>

            <View style={styles.cameraBottomSpacer} />
          </View>
        </SafeAreaView>
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="light" />
      <ScrollView
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
        bounces={false}
      >
        <ScreenHeader
          eyebrow="Museum Companion"
          title="ArtLens"
          subtitle="Identify paintings, explore art movements, and uncover archival details."
          rightSlot={
            <Pressable
              onPress={() => router.push('/history')}
              disabled={isAnalyzing}
              accessibilityRole="button"
              accessibilityLabel="View analysis history"
              style={({ pressed }) => [
                styles.historyPill,
                pressed && styles.historyPillPressed,
              ]}
            >
              <Text style={styles.historyPillText}>History</Text>
            </Pressable>
          }
        />

        {permissionDenied && (
          <MuseumCard tone="muted" style={styles.noticeCard}>
            <Text style={styles.noticeTitle}>Camera access is turned off</Text>
            <Text style={Typography.caption}>
              Enable camera permission in Settings to scan artworks in the gallery, or choose a photo from your library.
            </Text>
            <View style={styles.noticeActions}>
              <MuseumButton
                label="Open Settings"
                variant="secondary"
                onPress={() => Linking.openSettings()}
                style={styles.noticeButton}
              />
              <MuseumButton
                label="Library"
                variant="ghost"
                onPress={pickImage}
                style={styles.noticeButton}
              />
            </View>
          </MuseumCard>
        )}

        <View style={styles.stageSection}>
          {selectedImage ? (
            <View style={styles.previewWrapper}>
              <View style={styles.previewMat}>
                <Image
                  source={{ uri: selectedImage }}
                  style={styles.previewImage}
                  accessibilityLabel="Selected artwork preview"
                />
              </View>

              <View style={styles.replaceRow}>
                <MuseumButton
                  label="Retake Photo"
                  variant="secondary"
                  onPress={openCamera}
                  disabled={isAnalyzing}
                  style={styles.halfButton}
                />
                <MuseumButton
                  label="Replace Image"
                  variant="secondary"
                  onPress={pickImage}
                  disabled={isAnalyzing}
                  style={styles.halfButton}
                />
              </View>

              <MuseumCard tone="muted" style={styles.dipCard}>
                <Text style={Typography.eyebrow}>Image Processing</Text>
                <View style={styles.dipSegmentRow}>
                  {DIP_MODE_OPTIONS.map((option) => {
                    const isSelected = dipMode === option.value;
                    return (
                      <Pressable
                        key={option.value}
                        onPress={() => setDipMode(option.value)}
                        disabled={isAnalyzing}
                        accessibilityRole="radio"
                        accessibilityState={{ checked: isSelected, disabled: isAnalyzing }}
                        style={[
                          styles.dipOption,
                          isSelected && styles.dipOptionSelected,
                          isAnalyzing && styles.dipOptionDisabled,
                        ]}
                      >
                        <Text
                          style={[
                            styles.dipOptionText,
                            isSelected && styles.dipOptionTextSelected,
                          ]}
                        >
                          {option.label}
                        </Text>
                      </Pressable>
                    );
                  })}
                </View>
                <Text style={Typography.caption}>
                  {DIP_MODE_OPTIONS.find((o) => o.value === dipMode)?.description}
                </Text>
              </MuseumCard>
            </View>
          ) : (
            <Pressable
              onPress={openCamera}
              accessibilityRole="button"
              accessibilityLabel="Open camera to scan an artwork"
              style={({ pressed }) => [
                styles.viewfinderCard,
                pressed && styles.viewfinderPressed,
              ]}
            >
              <View style={styles.viewfinderInner}>
                <FrameBrackets color={Palette.accent} size={22} thickness={2} />
                <Text style={styles.viewfinderTitle}>Frame an Artwork</Text>
                <Text style={styles.viewfinderSubtitle}>
                  Tap to open the gallery viewfinder
                </Text>
              </View>
            </Pressable>
          )}
        </View>

        {isAnalyzing && <AnalysisLoadingState />}

        {analysisError && !isAnalyzing && (
          <MuseumCard tone="error" style={styles.noticeCard}>
            <Text style={styles.errorTitle}>Analysis could not be completed</Text>
            <Text style={styles.errorBody}>{analysisError}</Text>
            <MuseumButton
              label="Try Again"
              variant="secondary"
              onPress={handleAnalyze}
              style={styles.retryButton}
            />
          </MuseumCard>
        )}

        <View style={styles.actionsSection}>
          {selectedImage ? (
            <MuseumButton
              label={isAnalyzing ? 'Analyzing…' : 'Analyze Artwork'}
              variant="primary"
              onPress={handleAnalyze}
              loading={isAnalyzing}
              disabled={isAnalyzing}
            />
          ) : (
            <>
              <MuseumButton
                label="Scan Artwork"
                variant="primary"
                onPress={openCamera}
              />
              <MuseumButton
                label="Choose from Library"
                variant="secondary"
                onPress={pickImage}
              />
            </>
          )}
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
    flexGrow: 1,
    paddingHorizontal: Spacing.four,
    paddingTop: Spacing.three,
    paddingBottom: Spacing.four,
    gap: Spacing.four,
  },
  historyPill: {
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.borderStrong,
    paddingVertical: 8,
    paddingHorizontal: 14,
    borderRadius: Radii.pill,
  },
  historyPillPressed: {
    opacity: 0.72,
  },
  historyPillText: {
    ...Typography.button,
    fontSize: 13,
    color: Palette.ink,
  },
  stageSection: {
    flex: 1,
    justifyContent: 'center',
  },
  viewfinderCard: {
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.border,
    borderRadius: Radii.lg,
    padding: Spacing.four,
    minHeight: 280,
    justifyContent: 'center',
  },
  viewfinderPressed: {
    backgroundColor: Palette.surfaceMuted,
  },
  viewfinderInner: {
    position: 'relative',
    minHeight: 216,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: Spacing.four,
    gap: Spacing.two,
  },
  viewfinderTitle: {
    ...Typography.heading,
    textAlign: 'center',
  },
  viewfinderSubtitle: {
    ...Typography.caption,
    textAlign: 'center',
  },
  previewWrapper: {
    gap: Spacing.three,
  },
  previewMat: {
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.border,
    borderRadius: Radii.lg,
    padding: Spacing.three,
    alignItems: 'center',
    justifyContent: 'center',
  },
  previewImage: {
    width: '100%',
    height: 300,
    borderRadius: Radii.sm,
    resizeMode: 'contain',
  },
  replaceRow: {
    flexDirection: 'row',
    gap: Spacing.two,
  },
  halfButton: {
    flex: 1,
    minHeight: 46,
    paddingVertical: 11,
  },
  dipCard: {
    gap: Spacing.two,
    padding: 14,
  },
  dipSegmentRow: {
    flexDirection: 'row',
    backgroundColor: Palette.canvas,
    borderWidth: 1,
    borderColor: Palette.borderStrong,
    borderRadius: Radii.md,
    padding: 3,
    gap: 4,
  },
  dipOption: {
    flex: 1,
    paddingVertical: 9,
    borderRadius: Radii.sm,
    alignItems: 'center',
    justifyContent: 'center',
  },
  dipOptionSelected: {
    backgroundColor: Palette.accent,
  },
  dipOptionDisabled: {
    opacity: 0.6,
  },
  dipOptionText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    fontWeight: '600',
    color: Palette.inkSecondary,
  },
  dipOptionTextSelected: {
    color: Palette.accentText,
  },
  actionsSection: {
    gap: Spacing.two,
    marginTop: 'auto',
  },
  noticeCard: {
    gap: Spacing.two,
  },
  noticeTitle: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 14,
    fontWeight: '600',
    color: Palette.ink,
  },
  noticeActions: {
    flexDirection: 'row',
    gap: Spacing.two,
    marginTop: Spacing.one,
  },
  noticeButton: {
    flex: 1,
    minHeight: 42,
    paddingVertical: 9,
  },
  errorTitle: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 14,
    fontWeight: '600',
    color: Palette.error,
  },
  errorBody: {
    ...Typography.caption,
    color: Palette.inkSecondary,
  },
  retryButton: {
    marginTop: Spacing.one,
    minHeight: 44,
    paddingVertical: 10,
  },
  bracket: {
    position: 'absolute',
  },
  bracketTL: {
    top: 0,
    left: 0,
    borderTopLeftRadius: 3,
  },
  bracketTR: {
    top: 0,
    right: 0,
    borderTopRightRadius: 3,
  },
  bracketBL: {
    bottom: 0,
    left: 0,
    borderBottomLeftRadius: 3,
  },
  bracketBR: {
    bottom: 0,
    right: 0,
    borderBottomRightRadius: 3,
  },
  cameraContainer: {
    flex: 1,
    backgroundColor: Palette.cameraBackdrop,
  },
  cameraOverlay: {
    flex: 1,
    justifyContent: 'space-between',
    paddingHorizontal: Spacing.four,
    paddingVertical: Spacing.three,
  },
  cameraTopBar: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  cameraBrand: {
    fontFamily: Typography.heading.fontFamily,
    fontSize: 20,
    fontWeight: '500',
    color: Palette.cameraText,
    letterSpacing: 0.3,
  },
  cameraPill: {
    backgroundColor: Palette.cameraControlBg,
    borderWidth: 1,
    borderColor: 'rgba(243, 238, 229, 0.24)',
    paddingVertical: 9,
    paddingHorizontal: 16,
    borderRadius: Radii.pill,
    minWidth: 78,
    alignItems: 'center',
  },
  cameraPillPressed: {
    opacity: 0.7,
  },
  cameraPillText: {
    fontFamily: Typography.button.fontFamily,
    color: Palette.cameraText,
    fontSize: 14,
    fontWeight: '600',
  },
  frameContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    gap: Spacing.three,
  },
  cameraFrameGuide: {
    width: '84%',
    aspectRatio: 3 / 4,
    maxHeight: '72%',
    position: 'relative',
  },
  cameraHint: {
    fontFamily: Typography.caption.fontFamily,
    color: Palette.cameraText,
    fontSize: 13,
    backgroundColor: Palette.cameraControlBg,
    paddingHorizontal: 14,
    paddingVertical: 6,
    borderRadius: Radii.pill,
    overflow: 'hidden',
  },
  cameraBottomBar: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingBottom: Spacing.two,
  },
  cameraBottomSpacer: {
    minWidth: 78,
  },
  captureButton: {
    width: 74,
    height: 74,
    borderRadius: 37,
    borderWidth: 3,
    borderColor: Palette.cameraText,
    justifyContent: 'center',
    alignItems: 'center',
  },
  captureButtonPressed: {
    transform: [{ scale: 0.94 }],
  },
  captureButtonDisabled: {
    opacity: 0.4,
  },
  captureButtonInner: {
    width: 58,
    height: 58,
    borderRadius: 29,
    backgroundColor: Palette.cameraText,
  },
});
