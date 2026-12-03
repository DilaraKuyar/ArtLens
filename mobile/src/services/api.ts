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

export interface AnalyzeResponse {
  filename: string;
  mock: boolean;
  styles: PredictionItem[];
  match: ArtworkMatch;
}

export async function analyzeArtwork(imageUri: string): Promise<AnalyzeResponse> {
  const apiBaseUrl = getApiBaseUrl();
  const file = new File(imageUri);
  const formData = new FormData();
  formData.append('file', file);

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
    throw new Error(`Server error (${response.status}): ${errorText}`);
  }

  return (await response.json()) as AnalyzeResponse;
}
