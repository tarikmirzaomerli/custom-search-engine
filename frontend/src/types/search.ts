export type Ranker = 'baseline' | 'tfidf' | 'bm25' | 'bm25+boost' | 'hybrid';

export interface SearchResult {
  rank: number;
  doc_id: number;
  title: string;
  score: number;
  category: string;
  snippet: string;
}

export interface SearchResponse {
  query: string;
  ranker: Ranker;
  top_k: number;
  total_results: number;
  took_ms: number;
  results: SearchResult[];
}

export interface HealthResponse {
  status: string;
  service: string;
}

export interface RankerOption {
  value: Ranker;
  label: string;
  description: string;
}

export const RANKER_OPTIONS: RankerOption[] = [
  {
    value: 'hybrid',
    label: 'Hybrid Search (Optimized)',
    description: 'Min-Max score fusion combining BM25, TF-IDF, Title & Phrase signals',
  },
  {
    value: 'bm25+boost',
    label: 'BM25 + Metadata Boost',
    description: 'Okapi BM25 with Title & Category field weighting',
  },
  {
    value: 'bm25',
    label: 'BM25',
    description: 'Standard Okapi BM25 with length normalization & saturation',
  },
  {
    value: 'tfidf',
    label: 'TF-IDF',
    description: 'Smoothed Term Frequency - Inverse Document Frequency',
  },
  {
    value: 'baseline',
    label: 'Baseline',
    description: 'Simple term frequency summation (∑ TF)',
  },
];
