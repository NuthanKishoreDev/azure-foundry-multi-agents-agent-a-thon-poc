export type Decision = 'approved' | 'escalated';
export type Mode = 'offline' | 'foundry';
export interface Result {
  id: string; category: string; priority: string; sentiment: string;
  triageConfidence: number; confidence: number; article: string | {title?: string; content?: string; body?: string} | null;
  knowledgeArticleId: string | null; resolution: string; mode: Mode;
}
export interface Case extends Result { email: string; decision?: Decision; created: number }

async function request<T>(path: string, payload?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, { method: payload === undefined ? 'GET' : 'POST',
      ...(payload === undefined ? {} : { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }),
      signal: AbortSignal.timeout(120000),
    });
  } catch { throw new Error('The service could not be reached. Check the connection and try again.'); }
  if (!response.ok) throw new Error(`The service returned an error (${response.status}). Please try again.`);
  return response.json() as Promise<T>;
}
export const getHealth = () => request<{status: string; mode: Mode}>('/health');
export const processEmail = (email: string) => request<Result>('/api/process-email', {email});
export const recordDecision = (id: string, decision: Decision) => request<{decision: Decision}>(`/api/cases/${encodeURIComponent(id)}/decision`, {decision});
export const percent = (value: number) => `${Math.round(value <= 1 ? value * 100 : value)}%`;
