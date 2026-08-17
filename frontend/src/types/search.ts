export type Ranker = 'baseline' | 'tfidf' | 'bm25' | 'bm25+boost' | 'hybrid' | 'semantic' | 'semantic_hybrid';

export interface ResultExplanation {
  semantic_similarity?: number | null;
  bm25_score?: number | null;
  tfidf_score?: number | null;
  title_match?: boolean;
  phrase_match?: boolean;
  matched_terms?: string[];
  reason?: string;
}

export interface QueryAnalysis {
  original_query: string;
  normalized_query: string;
  tokens: string[];
  detected_terms: string[];
  query_type: string;
  is_weak_query?: boolean;
  feedback_message?: string | null;
}

export interface SearchResult {
  rank: number;
  doc_id: number;
  title: string;
  score: number;
  category: string;
  snippet: string;
  explanation?: ResultExplanation | null;
}

export interface SearchResponse {
  query: string;
  ranker: Ranker;
  top_k: number;
  total_results: number;
  took_ms: number;
  results: SearchResult[];
  query_analysis?: QueryAnalysis | null;
}

export interface SuggestionResponse {
  query: string;
  suggestions: string[];
  count: number;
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
    value: 'semantic_hybrid',
    label: 'Semantic Hybrid (Recommended)',
    description: 'Lexical BM25 + Dense Vector Cosine Similarity Fusion',
  },
  {
    value: 'semantic',
    label: 'Semantic Search (Vector)',
    description: 'Pure Dense Vector Cosine Similarity Search',
  },
  {
    value: 'hybrid',
    label: 'Lexical Hybrid',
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
