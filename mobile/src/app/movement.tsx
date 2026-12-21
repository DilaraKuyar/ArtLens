import { useState } from 'react';
import { Linking, Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { StatusBar } from 'expo-status-bar';

import { MuseumButton } from '@/components/museum/button';
import { MuseumCard } from '@/components/museum/card';
import { ScreenHeader } from '@/components/museum/screen-header';
import {
  getStyleKnowledge,
  type KnowledgeLanguage,
} from '@/contents/style-knowledge';
import { Palette, Radii, Spacing, Typography } from '@/constants/theme';

const UI_LABELS: Record<
  KnowledgeLanguage,
  {
    eyebrow: string;
    back: string;
    period: string;
    origins: string;
    context: string;
    historyTitle: string;
    traditionsTitle: string;
    showMore: string;
    showLess: string;
    characteristicsEyebrow: string;
    characteristicsTitle: string;
    characteristicsNote: string;
    distinguishingTitle: string;
    timelineTitle: string;
    artistsTitle: string;
    exampleArtworkTitle: string;
    whatToLookFor: string;
    viewInCollection: string;
    relatedTitle: string;
    legacyTitle: string;
    visitorTipTitle: string;
    sourcesTitle: string;
    possibleNoticeTitle: string;
    possibleNoticeBody: string;
    predictedContext: string;
    cataloguedContext: string;
    notFoundTitle: string;
    notFoundBody: string;
    returnHome: string;
  }
> = {
  en: {
    eyebrow: 'Movement Guide',
    back: 'Back',
    period: 'Approximate Period',
    origins: 'Origins',
    context: 'Historical Context',
    historyTitle: 'Detailed History',
    traditionsTitle: 'Artistic Traditions & Reaction',
    showMore: 'Read Full History',
    showLess: 'Collapse History',
    characteristicsEyebrow: 'General Reference',
    characteristicsTitle: 'Visual Characteristics',
    characteristicsNote:
      'General characteristics of this movement, not features detected in your photo.',
    distinguishingTitle: 'Distinguishing Note',
    timelineTitle: 'Historical Timeline',
    artistsTitle: 'Representative Artists',
    exampleArtworkTitle: 'Example Artwork',
    whatToLookFor: 'What to Look For',
    viewInCollection: 'View in Museum Collection',
    relatedTitle: 'Related Art Movements',
    legacyTitle: 'Legacy & Influence',
    visitorTipTitle: 'Gallery Visitor Tip',
    sourcesTitle: 'Museum Sources',
    possibleNoticeTitle: 'Possible Classification',
    possibleNoticeBody:
      'The model had low confidence for this prediction. This movement profile is shown as a possible reference rather than an established classification.',
    predictedContext: 'Predicted art movement from model analysis',
    cataloguedContext: 'Catalogued movement from the WikiArt collection record',
    notFoundTitle: 'Movement Profile Unavailable',
    notFoundBody:
      'No educational profile was found for the requested art movement.',
    returnHome: 'Return to Home',
  },
  tr: {
    eyebrow: 'Akım Rehberi',
    back: 'Geri',
    period: 'Yaklaşık Dönem',
    origins: 'Köken',
    context: 'Tarihsel Bağlam',
    historyTitle: 'Ayrıntılı Tarihçe',
    traditionsTitle: 'Sanatsal Gelenekler ve Tepki',
    showMore: 'Tam Tarihçeyi Oku',
    showLess: 'Tarihçeyi Daralt',
    characteristicsEyebrow: 'Genel Referans',
    characteristicsTitle: 'Görsel Özellikler',
    characteristicsNote:
      'Bunlar akımın genel özellikleridir; fotoğrafınızda tespit edilen özellikler değildir.',
    distinguishingTitle: 'Ayırt Edici Not',
    timelineTitle: 'Tarihsel Zaman Çizelgesi',
    artistsTitle: 'Temsilci Sanatçılar',
    exampleArtworkTitle: 'Örnek Eser',
    whatToLookFor: 'Neye Bakmalı',
    viewInCollection: 'Müze Koleksiyonunda Görüntüle',
    relatedTitle: 'İlişkili Sanat Akımları',
    legacyTitle: 'Miras ve Etki',
    visitorTipTitle: 'Müze Ziyaretçisi İpucu',
    sourcesTitle: 'Müze Kaynakları',
    possibleNoticeTitle: 'Olası Sınıflandırma',
    possibleNoticeBody:
      'Model bu tahmin için düşük güven bildirdi. Bu akım profili kesin bir sonuç değil, olası bir referans olarak sunulmaktadır.',
    predictedContext: 'Model analiziyle tahmin edilen sanat akımı',
    cataloguedContext: 'WikiArt koleksiyon kaydındaki kataloglanmış akım',
    notFoundTitle: 'Akım Profili Bulunamadı',
    notFoundBody: 'İstenen sanat akımı için bilgi profili bulunamadı.',
    returnHome: 'Ana Ekrana Dön',
  },
};

export default function MovementDetailScreen() {
  const router = useRouter();
  const { styleKey, source, confident, confidence } = useLocalSearchParams<{
    styleKey?: string;
    source?: string;
    confident?: string;
    confidence?: string;
  }>();

  const [lang, setLang] = useState<KnowledgeLanguage>('en');
  const [historyExpanded, setHistoryExpanded] = useState(false);
  const [sourcesExpanded, setSourcesExpanded] = useState(false);

  const t = UI_LABELS[lang];
  const profile = getStyleKnowledge(typeof styleKey === 'string' ? styleKey : null);

  const handleBack = () => {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.replace('/');
    }
  };

  const openExternalUrl = (url: string) => {
    Linking.openURL(url).catch(() => {});
  };

  if (!profile) {
    return (
      <SafeAreaView style={styles.container}>
        <StatusBar style="light" />
        <View style={styles.emptyContainer}>
          <ScreenHeader eyebrow={t.eyebrow} title="ArtLens" />
          <MuseumCard tone="muted" style={styles.sectionCard}>
            <Text style={styles.sectionHeading}>{t.notFoundTitle}</Text>
            <Text style={Typography.body}>{t.notFoundBody}</Text>
          </MuseumCard>
          <MuseumButton
            label={t.returnHome}
            variant="primary"
            onPress={() => router.replace('/')}
          />
        </View>
      </SafeAreaView>
    );
  }

  const isPredicted = source === 'predicted';
  const isCatalogued = source === 'catalogued';
  const isUncertain = isPredicted && confident === 'false';
  const historyParagraphs = profile.detailed_history[lang]
    .split('\n\n')
    .filter((p) => p.trim().length > 0);

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar style="light" />
      <ScrollView
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
      >
        <View style={styles.topActions}>
          <Pressable
            onPress={handleBack}
            accessibilityRole="button"
            style={({ pressed }) => [styles.pillButton, pressed && styles.pressed]}
          >
            <Text style={styles.pillText}>{t.back}</Text>
          </Pressable>

          <View style={styles.langToggle}>
            <Pressable
              onPress={() => setLang('en')}
              style={[styles.langOption, lang === 'en' && styles.langOptionActive]}
            >
              <Text
                style={[styles.langText, lang === 'en' && styles.langTextActive]}
              >
                EN
              </Text>
            </Pressable>
            <Pressable
              onPress={() => setLang('tr')}
              style={[styles.langOption, lang === 'tr' && styles.langOptionActive]}
            >
              <Text
                style={[styles.langText, lang === 'tr' && styles.langTextActive]}
              >
                TR
              </Text>
            </Pressable>
          </View>
        </View>

        <ScreenHeader
          eyebrow={t.eyebrow}
          title={profile.name[lang]}
          subtitle={profile.definition[lang]}
        />

        {isUncertain ? (
          <View style={styles.uncertainBanner}>
            <Text style={styles.uncertainTitle}>
              {t.possibleNoticeTitle}
              {confidence ? ` (${confidence}%)` : ''}
            </Text>
            <Text style={styles.uncertainBody}>{t.possibleNoticeBody}</Text>
          </View>
        ) : isPredicted ? (
          <Text style={styles.contextCaption}>
            {t.predictedContext}
            {confidence ? ` · ${confidence}%` : ''}
          </Text>
        ) : isCatalogued ? (
          <Text style={styles.contextCaption}>{t.cataloguedContext}</Text>
        ) : null}

        {/* Period, Origins & Historical Context */}
        <MuseumCard style={styles.sectionCard}>
          <View style={styles.metaGrid}>
            <View style={styles.metaItem}>
              <Text style={Typography.eyebrow}>{t.period}</Text>
              <Text style={styles.metaValue}>
                {profile.approximate_period[lang]}
              </Text>
            </View>
            <View style={styles.metaItem}>
              <Text style={Typography.eyebrow}>{t.origins}</Text>
              <Text style={styles.metaValue}>{profile.origins[lang]}</Text>
            </View>
          </View>

          <View style={styles.divider} />

          <View style={styles.textBlock}>
            <Text style={Typography.eyebrow}>{t.context}</Text>
            <Text style={Typography.body}>{profile.historical_context[lang]}</Text>
          </View>
        </MuseumCard>

        {/* Expandable Detailed History & Artistic Traditions */}
        <MuseumCard style={styles.sectionCard}>
          <Text style={styles.sectionHeading}>{t.historyTitle}</Text>
          <Text style={Typography.body}>{historyParagraphs[0]}</Text>

          {historyExpanded && (
            <View style={styles.expandedBlock}>
              {historyParagraphs.slice(1).map((paragraph, idx) => (
                <Text key={idx} style={Typography.body}>
                  {paragraph}
                </Text>
              ))}

              <View style={styles.divider} />
              <View style={styles.textBlock}>
                <Text style={Typography.eyebrow}>{t.traditionsTitle}</Text>
                <Text style={Typography.body}>{profile.reaction_to[lang]}</Text>
              </View>
            </View>
          )}

          <Pressable
            onPress={() => setHistoryExpanded((prev) => !prev)}
            accessibilityRole="button"
            style={({ pressed }) => [
              styles.expandTrigger,
              pressed && styles.pressed,
            ]}
          >
            <Text style={styles.expandTriggerText}>
              {historyExpanded ? t.showLess : t.showMore}
            </Text>
          </Pressable>
        </MuseumCard>

        {/* Visual Characteristics & Distinguishing Note */}
        <MuseumCard style={styles.sectionCard}>
          <View style={styles.textBlock}>
            <Text style={Typography.eyebrow}>{t.characteristicsEyebrow}</Text>
            <Text style={styles.sectionHeading}>{t.characteristicsTitle}</Text>
            <Text style={Typography.caption}>{t.characteristicsNote}</Text>
          </View>

          <View style={styles.bulletList}>
            {profile.visual_characteristics[lang].map((feature, idx) => (
              <View key={idx} style={styles.bulletRow}>
                <View style={styles.bulletDot} />
                <Text style={styles.bulletText}>{feature}</Text>
              </View>
            ))}
          </View>

          <View style={styles.divider} />

          <View style={styles.textBlock}>
            <Text style={Typography.eyebrow}>{t.distinguishingTitle}</Text>
            <Text style={Typography.body}>{profile.distinguishing_note[lang]}</Text>
          </View>
        </MuseumCard>

        {/* Historical Timeline */}
        <MuseumCard style={styles.sectionCard}>
          <Text style={styles.sectionHeading}>{t.timelineTitle}</Text>
          <View style={styles.timelineList}>
            {profile.timeline.map((entry, idx) => (
              <View key={`${entry.period}-${idx}`} style={styles.timelineRow}>
                <Text style={styles.timelinePeriod}>{entry.period}</Text>
                <Text style={styles.timelineDesc}>{entry.description[lang]}</Text>
              </View>
            ))}
          </View>
        </MuseumCard>

        {/* Representative Artists & Example Artwork */}
        <MuseumCard style={styles.sectionCard}>
          <Text style={styles.sectionHeading}>{t.artistsTitle}</Text>
          <View style={styles.tagWrap}>
            {profile.representative_artists.map((artist) => (
              <View key={artist} style={styles.artistTag}>
                <Text style={styles.artistTagText}>{artist}</Text>
              </View>
            ))}
          </View>

          <View style={styles.divider} />

          <View style={styles.textBlock}>
            <Text style={Typography.eyebrow}>{t.exampleArtworkTitle}</Text>
            <Text style={styles.exampleTitle}>{profile.example_artwork.title}</Text>
            <Text style={Typography.caption}>
              {profile.example_artwork.artist} · {profile.example_artwork.date} ·{' '}
              {profile.example_artwork.collection}
            </Text>
          </View>

          <View style={styles.tipBox}>
            <Text style={Typography.eyebrow}>{t.whatToLookFor}</Text>
            <Text style={Typography.body}>
              {profile.example_artwork.what_to_look_for[lang]}
            </Text>
          </View>

          {profile.example_artwork.url ? (
            <Pressable
              onPress={() => openExternalUrl(profile.example_artwork.url)}
              style={({ pressed }) => [styles.linkRow, pressed && styles.pressed]}
            >
              <Text style={styles.linkText}>{t.viewInCollection} →</Text>
            </Pressable>
          ) : null}
        </MuseumCard>

        {/* Related Art Movements */}
        {profile.related_styles.length > 0 && (
          <MuseumCard style={styles.sectionCard}>
            <Text style={styles.sectionHeading}>{t.relatedTitle}</Text>
            <View style={styles.tagWrap}>
              {profile.related_styles.map((relKey) => {
                const relProfile = getStyleKnowledge(relKey);
                const label = relProfile ? relProfile.name[lang] : relKey;
                return (
                  <Pressable
                    key={relKey}
                    onPress={() =>
                      router.push({
                        pathname: '/movement',
                        params: { styleKey: relKey, source: 'related' },
                      })
                    }
                    style={({ pressed }) => [
                      styles.relatedPill,
                      pressed && styles.pressed,
                    ]}
                  >
                    <Text style={styles.relatedPillText}>{label} →</Text>
                  </Pressable>
                );
              })}
            </View>
          </MuseumCard>
        )}

        {/* Legacy & Visitor Tip */}
        <MuseumCard style={styles.sectionCard}>
          <View style={styles.textBlock}>
            <Text style={Typography.eyebrow}>{t.legacyTitle}</Text>
            <Text style={Typography.body}>{profile.legacy[lang]}</Text>
          </View>

          <View style={styles.divider} />

          <View style={styles.textBlock}>
            <Text style={Typography.eyebrow}>{t.visitorTipTitle}</Text>
            <Text style={Typography.body}>{profile.visitor_tip[lang]}</Text>
          </View>
        </MuseumCard>

        {/* Expandable Sources */}
        {profile.sources.length > 0 && (
          <MuseumCard tone="muted" style={styles.sectionCard}>
            <Pressable
              onPress={() => setSourcesExpanded((prev) => !prev)}
              style={styles.sourcesHeader}
            >
              <Text style={Typography.eyebrow}>
                {t.sourcesTitle} ({profile.sources.length})
              </Text>
              <Text style={styles.expandTriggerText}>
                {sourcesExpanded ? '−' : '+'}
              </Text>
            </Pressable>

            {sourcesExpanded && (
              <View style={styles.sourcesList}>
                {profile.sources.map((src, idx) => (
                  <Pressable
                    key={`${src.url}-${idx}`}
                    onPress={() => openExternalUrl(src.url)}
                    style={({ pressed }) => [
                      styles.sourceItem,
                      pressed && styles.pressed,
                    ]}
                  >
                    <Text style={styles.sourceOrg}>{src.organization}</Text>
                    <Text style={styles.sourceTitle}>{src.title} →</Text>
                  </Pressable>
                ))}
              </View>
            )}
          </MuseumCard>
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
  topActions: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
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
  langToggle: {
    flexDirection: 'row',
    backgroundColor: Palette.surface,
    borderWidth: 1,
    borderColor: Palette.borderStrong,
    borderRadius: Radii.pill,
    padding: 3,
  },
  langOption: {
    paddingVertical: 5,
    paddingHorizontal: 12,
    borderRadius: Radii.pill,
  },
  langOptionActive: {
    backgroundColor: Palette.accent,
  },
  langText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 12,
    fontWeight: '600',
    color: Palette.inkSecondary,
  },
  langTextActive: {
    color: Palette.accentText,
  },
  pressed: {
    opacity: 0.72,
  },
  uncertainBanner: {
    backgroundColor: Palette.accentSoft,
    borderWidth: 1,
    borderColor: Palette.accent,
    borderRadius: Radii.md,
    padding: 14,
    gap: 4,
  },
  uncertainTitle: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    fontWeight: '600',
    color: Palette.accent,
  },
  uncertainBody: {
    ...Typography.caption,
    color: Palette.ink,
  },
  contextCaption: {
    ...Typography.caption,
    color: Palette.accent,
  },
  sectionCard: {
    gap: Spacing.three,
    padding: 20,
  },
  sectionHeading: {
    ...Typography.heading,
    fontSize: 21,
  },
  metaGrid: {
    gap: Spacing.three,
  },
  metaItem: {
    gap: 4,
  },
  metaValue: {
    fontFamily: Typography.body.fontFamily,
    fontSize: 15,
    fontWeight: '500',
    color: Palette.ink,
  },
  divider: {
    height: StyleSheet.hairlineWidth,
    backgroundColor: Palette.borderStrong,
  },
  textBlock: {
    gap: 6,
  },
  expandedBlock: {
    gap: Spacing.three,
  },
  expandTrigger: {
    alignSelf: 'flex-start',
    paddingVertical: 4,
  },
  expandTriggerText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 14,
    fontWeight: '600',
    color: Palette.accent,
  },
  bulletList: {
    gap: 10,
  },
  bulletRow: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 10,
  },
  bulletDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    backgroundColor: Palette.accent,
    marginTop: 8,
  },
  bulletText: {
    ...Typography.body,
    color: Palette.ink,
    flex: 1,
  },
  timelineList: {
    gap: 14,
  },
  timelineRow: {
    borderLeftWidth: 2,
    borderLeftColor: Palette.accent,
    paddingLeft: 12,
    gap: 3,
  },
  timelinePeriod: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    fontWeight: '600',
    color: Palette.accent,
  },
  timelineDesc: {
    ...Typography.body,
    fontSize: 14,
    color: Palette.ink,
  },
  tagWrap: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  artistTag: {
    backgroundColor: Palette.surfaceMuted,
    borderWidth: 1,
    borderColor: Palette.border,
    paddingVertical: 6,
    paddingHorizontal: 12,
    borderRadius: Radii.pill,
  },
  artistTagText: {
    fontFamily: Typography.body.fontFamily,
    fontSize: 13,
    color: Palette.ink,
  },
  exampleTitle: {
    ...Typography.heading,
    fontSize: 19,
  },
  tipBox: {
    backgroundColor: Palette.surfaceMuted,
    borderRadius: Radii.md,
    padding: 12,
    gap: 4,
  },
  linkRow: {
    alignSelf: 'flex-start',
    paddingVertical: 4,
  },
  linkText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 14,
    fontWeight: '600',
    color: Palette.accent,
  },
  relatedPill: {
    backgroundColor: Palette.accentSoft,
    borderWidth: 1,
    borderColor: Palette.accent,
    paddingVertical: 8,
    paddingHorizontal: 14,
    borderRadius: Radii.pill,
  },
  relatedPillText: {
    fontFamily: Typography.button.fontFamily,
    fontSize: 13,
    fontWeight: '600',
    color: Palette.accent,
  },
  sourcesHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  sourcesList: {
    gap: 12,
    paddingTop: 4,
  },
  sourceItem: {
    gap: 2,
  },
  sourceOrg: {
    ...Typography.caption,
    color: Palette.inkMuted,
  },
  sourceTitle: {
    fontFamily: Typography.body.fontFamily,
    fontSize: 14,
    fontWeight: '500',
    color: Palette.accent,
  },
});
