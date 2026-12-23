import { File, Paths } from 'expo-file-system';

import { type AnalyzeResponse, type DipMode } from './api';

export type StoredAnalyzeResponse = Omit<AnalyzeResponse, 'processed_image'>;

export interface HistoryRecord {
  id: string;
  analyzedAt: string;
  dipMode: DipMode;
  result: StoredAnalyzeResponse;
}

interface StoredHistoryPayload {
  version: number;
  records: HistoryRecord[];
}

const HISTORY_FILE = new File(Paths.document, 'artlens_analysis_history.json');
const HISTORY_SCHEMA_VERSION = 1;
const MAX_HISTORY_RECORDS = 100;

function isValidDipMode(value: unknown): value is DipMode {
  return value === 'auto' || value === 'full' || value === 'off';
}

function isValidHistoryRecord(item: unknown): item is HistoryRecord {
  if (!item || typeof item !== 'object') {
    return false;
  }
  const rec = item as Partial<HistoryRecord>;
  return (
    typeof rec.id === 'string' &&
    rec.id.length > 0 &&
    typeof rec.analyzedAt === 'string' &&
    isValidDipMode(rec.dipMode) &&
    Boolean(rec.result) &&
    typeof rec.result === 'object' &&
    Array.isArray(rec.result?.styles) &&
    Boolean(rec.result?.match)
  );
}

async function persistRecords(records: HistoryRecord[]): Promise<void> {
  const payload: StoredHistoryPayload = {
    version: HISTORY_SCHEMA_VERSION,
    records: records.slice(0, MAX_HISTORY_RECORDS),
  };
  HISTORY_FILE.write(JSON.stringify(payload));
}

export async function loadHistory(): Promise<HistoryRecord[]> {
  try {
    if (!HISTORY_FILE.exists) {
      return [];
    }
    const raw = await HISTORY_FILE.text();
    if (!raw.trim()) {
      return [];
    }
    const parsed = JSON.parse(raw) as Partial<StoredHistoryPayload>;
    if (
      !parsed ||
      typeof parsed !== 'object' ||
      parsed.version !== HISTORY_SCHEMA_VERSION ||
      !Array.isArray(parsed.records)
    ) {
      return [];
    }
    return parsed.records.filter(isValidHistoryRecord);
  } catch {
    return [];
  }
}

export async function saveAnalysisToHistory(
  result: AnalyzeResponse,
  dipMode: DipMode
): Promise<HistoryRecord | null> {
  try {
    const { processed_image: _omitted, ...storableResult } = result;
    const record: HistoryRecord = {
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      analyzedAt: new Date().toISOString(),
      dipMode,
      result: storableResult,
    };

    const existing = await loadHistory();
    const updated = [record, ...existing].slice(0, MAX_HISTORY_RECORDS);
    await persistRecords(updated);
    return record;
  } catch {
    return null;
  }
}

export async function getHistoryRecordById(
  id: string
): Promise<HistoryRecord | null> {
  const records = await loadHistory();
  return records.find((rec) => rec.id === id) ?? null;
}

export async function deleteHistoryRecord(id: string): Promise<HistoryRecord[]> {
  try {
    const existing = await loadHistory();
    const updated = existing.filter((rec) => rec.id !== id);
    await persistRecords(updated);
    return updated;
  } catch {
    return [];
  }
}

export async function clearAllHistory(): Promise<void> {
  try {
    await persistRecords([]);
  } catch {
    // Ignore storage errors on clear
  }
}
