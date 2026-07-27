export const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

export interface TopFactor {
  feature: string;
  value: number;
}

export interface AnalyzeResponse {
  url: string;
  ml_verdict: string;
  threat_intel_verdict: string;
  combined_risk_score: number;
  top_factors: TopFactor[];
  cached: boolean;
  response_time_ms: number;
  model_version: string;
}

export interface ReportResponse {
  id: number;
  status: string;
}

export async function analyzeUrl(url: string): Promise<AnalyzeResponse | null> {
  try {
    const res = await fetch(`${API_BASE_URL}/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ url }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Failed to analyze URL:', err);
    return null;
  }
}

export async function reportUrl(url: string, description: string = ''): Promise<ReportResponse | null> {
  try {
    const res = await fetch(`${API_BASE_URL}/reports`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        url,
        report_type: 'url',
        description,
      }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error('Failed to report URL:', err);
    return null;
  }
}
