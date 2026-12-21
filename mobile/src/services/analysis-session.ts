import { type AnalyzeResponse, type DipMode } from './api';

export interface AnalysisSession {
  imageUri: string;
  dipMode: DipMode;
  result: AnalyzeResponse;
}

let currentSession: AnalysisSession | null = null;

export function setAnalysisSession(session: AnalysisSession | null): void {
  currentSession = session;
}

export function getAnalysisSession(): AnalysisSession | null {
  return currentSession;
}
