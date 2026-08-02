import { 
  Account, IntentScore, AccountDetailResponse, 
  SystemOverviewStats, OutboundSequence, SignalItem 
} from '../types';

// Same-origin on Vercel (rewrites /api → FastAPI). Override with VITE_API_BASE if needed.
const API_BASE = (import.meta as any).env?.VITE_API_BASE || '/api/v1';

/** Abort hung requests so the dashboard never stays on "Loading..." forever. */
async function fetchJson<T>(url: string, init?: RequestInit, timeoutMs = 20000): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...init, signal: controller.signal });
    if (!res.ok) throw new Error(`Request failed (${res.status}): ${url}`);
    return res.json() as Promise<T>;
  } finally {
    clearTimeout(timer);
  }
}

export async function fetchStats(): Promise<SystemOverviewStats> {
  return fetchJson<SystemOverviewStats>(`${API_BASE}/stats`, undefined, 15000);
}

export async function fetchAccounts(query?: string, icpOnly?: boolean): Promise<Account[]> {
  const params = new URLSearchParams();
  if (query) params.append('query', query);
  if (icpOnly) params.append('icp_only', 'true');
  return fetchJson<Account[]>(`${API_BASE}/accounts?${params.toString()}`, undefined, 15000);
}

export async function fetchScores(tier?: string): Promise<IntentScore[]> {
  const url = tier ? `${API_BASE}/scores?tier=${tier}` : `${API_BASE}/scores`;
  return fetchJson<IntentScore[]>(url, undefined, 20000);
}

export async function fetchAccountDetail(id: string): Promise<AccountDetailResponse> {
  // Fast path: Python score + signals only. LLM outbound is on-demand via /activate.
  return fetchJson<AccountDetailResponse>(
    `${API_BASE}/accounts/${id}?generate_outbound=false&use_llm=false`,
    undefined,
    20000
  );
}

export async function fetchArchitecture(): Promise<any> {
  return fetchJson(`${API_BASE}/architecture`, undefined, 10000);
}

export async function triggerSignalCapture(id: string, keyword?: string): Promise<SignalItem[]> {
  const url = keyword 
    ? `${API_BASE}/signals/capture/${id}?keyword=${encodeURIComponent(keyword)}`
    : `${API_BASE}/signals/capture/${id}`;
  const res = await fetch(url, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to capture signal');
  return res.json();
}

export async function generateOutbound(id: string): Promise<OutboundSequence> {
  const res = await fetch(`${API_BASE}/activate/${id}`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to generate outbound sequence');
  return res.json();
}

export async function fetchMemo(): Promise<{ filename: string; content: string }> {
  const res = await fetch(`${API_BASE}/memo`);
  if (!res.ok) throw new Error('Failed to fetch memo');
  return res.json();
}

export interface RankedCompany {
  rank: number;
  account_id: string;
  brand_name: string;
  domain: string;
  vertical: string;
  estimated_gmv: string;
  intent_score: number;
  intent_tier: string;
  signal_count: number;
  buying_triggers: string;
}

export async function fetchRanking(topN?: number): Promise<{ total: number; returned: number; ranking: RankedCompany[] }> {
  const url = topN ? `${API_BASE}/ranking?top_n=${topN}` : `${API_BASE}/ranking`;
  const res = await fetch(url);
  if (!res.ok) throw new Error('Failed to fetch ranking');
  return res.json();
}

export async function downloadExportCsv(includeOutbound: boolean = true): Promise<void> {
  const res = await fetch(`${API_BASE}/export/csv?include_outbound=${includeOutbound}`);
  if (!res.ok) throw new Error('Failed to export CSV');
  const blob = await res.blob();
  const disposition = res.headers.get('Content-Disposition') || '';
  const match = disposition.match(/filename="?([^"]+)"?/);
  const filename = match?.[1] || 'clickpost_intent_export.csv';
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

export async function runPipeline(
  liveCollect: boolean = false,
  includeOutbound: boolean = true,
  topN: number = 5
): Promise<any> {
  const params = new URLSearchParams({
    live_collect: String(liveCollect),
    include_outbound: String(includeOutbound),
    top_n: String(topN),
  });
  const res = await fetch(`${API_BASE}/pipeline/run?${params.toString()}`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to run pipeline');
  return res.json();
}

export async function collectAllData(live: boolean = false): Promise<any> {
  const res = await fetch(`${API_BASE}/collect?live=${live}`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to run data collection');
  return res.json();
}
