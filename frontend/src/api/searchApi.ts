import type {
  CompareResponse,
  CreateDocumentRequest,
  CreateDocumentResponse,
  DocumentDetailResponse,
  DocumentStatsResponse,
  HealthResponse,
  Ranker,
  SearchResponse,
  SuggestionResponse,
} from '../types/search';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '';

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
    this.name = 'ApiError';
  }
}

export async function fetchHealth(): Promise<HealthResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/health`, {
      method: 'GET',
      headers: { Accept: 'application/json' },
    });
    if (!response.ok) {
      throw new ApiError(`Health check failed with status ${response.status}`, response.status);
    }
    return await response.json();
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Unable to connect to search server.', 0);
  }
}

export async function fetchSuggestions(query: string, limit: number = 5): Promise<SuggestionResponse> {
  const clean = query.trim();
  if (!clean) {
    return { query: '', suggestions: [], count: 0 };
  }

  const params = new URLSearchParams({ q: clean, limit: limit.toString() });
  const url = `${API_BASE_URL}/api/suggestions?${params.toString()}`;

  try {
    const response = await fetch(url, {
      method: 'GET',
      headers: { Accept: 'application/json' },
    });
    if (!response.ok) {
      return { query: clean, suggestions: [], count: 0 };
    }
    return await response.json();
  } catch {
    return { query: clean, suggestions: [], count: 0 };
  }
}

export async function search(
  query: string,
  ranker: Ranker = 'semantic',
  topK: number = 10
): Promise<SearchResponse> {
  const cleanQuery = query.trim();
  if (!cleanQuery) {
    throw new ApiError('Query cannot be empty.', 400);
  }

  const params = new URLSearchParams({
    q: cleanQuery,
    ranker: ranker,
    top_k: topK.toString(),
  });

  const url = `${API_BASE_URL}/api/search?${params.toString()}`;

  try {
    const response = await fetch(url, {
      method: 'GET',
      headers: { Accept: 'application/json' },
    });

    if (!response.ok) {
      let errorDetail = `Search request failed with status ${response.status}`;
      try {
        const errorJson = await response.json();
        if (errorJson && errorJson.detail) {
          errorDetail = typeof errorJson.detail === 'string' ? errorJson.detail : JSON.stringify(errorJson.detail);
        }
      } catch {
        // Ignore json parse error
      }
      if (import.meta.env.DEV) {
        console.error(`[SearchApi Error] URL: ${url}, Status: ${response.status}, Detail: ${errorDetail}`);
      }
      throw new ApiError(errorDetail, response.status);
    }

    const data = await response.json();
    if (import.meta.env.DEV) {
      console.debug(`[SearchApi Success] URL: ${url}, Status: ${response.status}, Results: ${data.results?.length ?? 0}`);
    }
    return data;
  } catch (error) {
    if (import.meta.env.DEV) {
      console.error(`[SearchApi Network/Fetch Error] URL: ${url}, Error:`, error);
    }
    if (error instanceof ApiError) throw error;
    throw new ApiError('Unable to connect to the search server. Please verify backend service is running.', 0);
  }
}

export async function fetchDocumentStats(): Promise<DocumentStatsResponse> {
  const response = await fetch(`${API_BASE_URL}/api/documents/stats`, {
    method: 'GET',
    headers: { Accept: 'application/json' },
  });
  if (!response.ok) {
    throw new ApiError(`Failed to fetch document stats (${response.status})`, response.status);
  }
  return await response.json();
}

export async function fetchDocumentById(docId: number): Promise<DocumentDetailResponse> {
  const response = await fetch(`${API_BASE_URL}/api/documents/${docId}`, {
    method: 'GET',
    headers: { Accept: 'application/json' },
  });
  if (!response.ok) {
    let detail = `Failed to load document #${docId}`;
    try {
      const json = await response.json();
      if (json?.detail) detail = String(json.detail);
    } catch {
      // ignore parse errors
    }
    throw new ApiError(detail, response.status);
  }
  return await response.json();
}

export async function createDocument(payload: CreateDocumentRequest): Promise<CreateDocumentResponse> {
  const response = await fetch(`${API_BASE_URL}/api/documents`, {
    method: 'POST',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    let detail = `Failed to index document (${response.status})`;
    try {
      const json = await response.json();
      if (json?.detail) {
        detail = typeof json.detail === 'string' ? json.detail : JSON.stringify(json.detail);
      }
    } catch {
      // ignore parse errors
    }
    throw new ApiError(detail, response.status);
  }
  return await response.json();
}

export async function compareRankers(
  query: string,
  left: Ranker = 'bm25',
  right: Ranker = 'quality_adaptive_ranker',
  topK: number = 10
): Promise<CompareResponse> {
  const cleanQuery = query.trim();
  if (!cleanQuery) {
    throw new ApiError('Query cannot be empty.', 400);
  }
  const params = new URLSearchParams({
    q: cleanQuery,
    left,
    right,
    top_k: topK.toString(),
  });
  const response = await fetch(`${API_BASE_URL}/api/compare?${params.toString()}`, {
    method: 'GET',
    headers: { Accept: 'application/json' },
  });
  if (!response.ok) {
    let detail = `Comparison failed (${response.status})`;
    try {
      const json = await response.json();
      if (json?.detail) detail = String(json.detail);
    } catch {
      // ignore parse errors
    }
    throw new ApiError(detail, response.status);
  }
  return await response.json();
}
