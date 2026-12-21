import rawKnowledge from './style_knowledge.json';

export type KnowledgeLanguage = 'en' | 'tr';

export interface LocalizedText {
  en: string;
  tr: string;
}

export interface LocalizedList {
  en: string[];
  tr: string[];
}

export interface TimelineEntry {
  period: string;
  description: LocalizedText;
}

export interface ExampleArtwork {
  title: string;
  artist: string;
  date: string;
  collection: string;
  url: string;
  what_to_look_for: LocalizedText;
}

export interface KnowledgeSource {
  organization: string;
  title: string;
  url: string;
}

export interface StyleKnowledgeProfile {
  name: LocalizedText;
  approximate_period: LocalizedText;
  origins: LocalizedText;
  definition: LocalizedText;
  historical_context: LocalizedText;
  visual_characteristics: LocalizedList;
  timeline: TimelineEntry[];
  representative_artists: string[];
  example_artwork: ExampleArtwork;
  visitor_tip: LocalizedText;
  related_styles: string[];
  distinguishing_note: LocalizedText;
  sources: KnowledgeSource[];
  history_relationship_type: string;
  reaction_to: LocalizedText;
  detailed_history: LocalizedText;
  legacy: LocalizedText;
}

export interface StyleKnowledgeDataset {
  schema_version: string;
  project: string;
  languages: KnowledgeLanguage[];
  default_language: KnowledgeLanguage;
  styles: Record<string, StyleKnowledgeProfile>;
}

const dataset = rawKnowledge as unknown as StyleKnowledgeDataset;

const normalizedIndex: Record<string, string> = {};
for (const key of Object.keys(dataset.styles)) {
  normalizedIndex[normalizeKey(key)] = key;
}

function normalizeKey(value: string): string {
  return value.replace(/_/g, ' ').trim().toLowerCase();
}

export function getAllStyleKeys(): string[] {
  return Object.keys(dataset.styles);
}

export function getStyleKnowledge(
  styleKey: string | null | undefined
): StyleKnowledgeProfile | null {
  if (!styleKey) {
    return null;
  }

  if (dataset.styles[styleKey]) {
    return dataset.styles[styleKey];
  }

  const canonicalKey = normalizedIndex[normalizeKey(styleKey)];
  return canonicalKey ? dataset.styles[canonicalKey] : null;
}
