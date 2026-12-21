import { File } from 'expo-file-system';
import { fetch } from 'expo/fetch';

function getApiBaseUrl(): string {
  const apiUrl = process.env.EXPO_PUBLIC_API_URL?.trim();
  if (!apiUrl) {
    throw new Error(
      'Backend API URL is not configured. Set EXPO_PUBLIC_API_URL in mobile/.env.'
    );
  }
  return apiUrl.replace(/\/+$/, '');
}

export interface PredictionItem {
  name: string;
  confidence: number;
}

export interface ArtworkMatch {
  found: boolean;
  id?: number | null;
  title?: string | null;
  artist?: string | null;
  style?: string | null;
  genre?: string | null;
  year?: string | null;
  similarity?: number | null;
}

export type DipMode = 'auto' | 'full' | 'off';

export interface ProcessedImagePreview {
  mime_type: string;
  base64: string;
  width: number;
  height: number;
}

export interface AnalyzeResponse {
  styles: PredictionItem[];
  style_confident?: boolean;
  style_warning?: string;
  match: ArtworkMatch;
  match_error?: string;
  metadata_error?: string;
  processed_image?: ProcessedImagePreview | null;
}

function extractErrorMessage(errorText: string, status: number): string {
  const trimmed = errorText.trim();
  if (!trimmed) {
    return `Server error (${status}).`;
  }
  try {
    const parsed = JSON.parse(trimmed) as { detail?: unknown };
    if (typeof parsed?.detail === 'string' && parsed.detail.trim().length > 0) {
      return parsed.detail.trim();
    }
  } catch {
    // Non-JSON response; fall back to raw text below
  }
  return `Server error (${status}): ${trimmed}`;
}

export async function analyzeArtwork(
  imageUri: string,
  dipMode: DipMode = 'auto',
  includeProcessedImage = true
): Promise<AnalyzeResponse> {
  const apiBaseUrl = getApiBaseUrl();
  const file = new File(imageUri);
  const formData = new FormData();
  formData.append('file', file);
  formData.append('dip_mode', dipMode);
  formData.append('include_processed_image', String(includeProcessedImage));

  let response: Awaited<ReturnType<typeof fetch>>;
  try {
    response = await fetch(`${apiBaseUrl}/api/analyze`, {
      method: 'POST',
      body: formData,
    });
  } catch (error) {
    const details = error instanceof Error ? error.message : String(error);
    throw new Error(`Could not connect to the server: ${details}`);
  }

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(extractErrorMessage(errorText, response.status));
  }

  return (await response.json()) as AnalyzeResponse;
}
