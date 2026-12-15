export type Ranker =
  | 'semantic'
  | 'quality_adaptive_ranker'
  | 'semantic_hybrid'
  | 'semantic_hybrid_v2'
  | 'adaptive_semantic_hybrid'
  | 'phase20_ranker'
  | 'hybrid'
  | 'bm25+boost'
  | 'bm25'
  | 'tfidf'
  | 'baseline';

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

export interface DocumentDetailResponse {
  doc_id: number;
  title: string;
  content: string;
  category: string;
  word_count: number;
  metadata: Record<string, unknown>;
}

export interface CreateDocumentRequest {
  title: string;
  content: string;
  category: string;
}

export interface CreateDocumentResponse {
  doc_id: number;
  title: string;
  category: string;
  word_count: number;
  total_documents: number;
  message: string;
}

export interface DocumentStatsResponse {
  total_documents: number;
  categories: string[];
}

export interface CompareResultItem extends SearchResult {
  rank_delta?: number | null;
}

export interface CompareSide {
  ranker: Ranker;
  took_ms: number;
  total_results: number;
  results: CompareResultItem[];
}

export interface CompareResponse {
  query: string;
  top_k: number;
  left: CompareSide;
  right: CompareSide;
  overlap_count: number;
  jaccard_at_k: number;
  shared_doc_ids: number[];
}

export interface RankerOption {
  value: Ranker;
  label: string;
  description: string;
}

export const RANKER_OPTIONS: RankerOption[] = [
  {
    value: 'semantic',
    label: 'Semantic Search (Production Default)',
    description: 'Dense Vector Cosine Similarity Search',
  },
  {
    value: 'quality_adaptive_ranker',
    label: 'Quality Adaptive Ranker (Phase 21)',
    description: 'Query-Aware Dense Vector Semantic Anchor with Selective Signal Gating',
  },
  {
    value: 'semantic_hybrid',
    label: 'Semantic Hybrid',
    description: 'Lexical BM25 + Dense Vector Cosine Similarity Fusion',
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
