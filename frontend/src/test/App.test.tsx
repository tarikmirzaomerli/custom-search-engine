import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import App from '../App';
import * as searchApi from '../api/searchApi';
import type { SearchResponse, HealthResponse, SuggestionResponse } from '../types/search';

vi.mock('../api/searchApi');

describe('Tarık Search Engine Frontend UI', () => {
  const mockHealthSuccess: HealthResponse = { status: 'ok', service: 'custom-search-engine' };
  const mockSearchSuccess: SearchResponse = {
    query: 'binary search',
    ranker: 'semantic_hybrid',
    top_k: 10,
    total_results: 1,
    took_ms: 4.5,
    results: [
      {
        rank: 1,
        doc_id: 1,
        title: 'Binary Search Algorithm',
        score: 41.2773,
        category: 'Algorithms',
        snippet: 'Binary search is an efficient searching algorithm in sorted arrays.',
        explanation: {
          semantic_similarity: 0.82,
          bm25_score: 4.25,
          title_match: true,
          phrase_match: true,
          matched_terms: ['binary', 'search'],
          reason: 'Strong semantic match • Title match',
        },
      },
    ],
    query_analysis: {
      original_query: 'binary search',
      normalized_query: 'binary search',
      tokens: ['binary', 'search'],
      detected_terms: ['binary', 'search'],
      query_type: 'conceptual',
      is_weak_query: false,
    },
  };

  const mockSecondSearchSuccess: SearchResponse = {
    query: 'binary search trees',
    ranker: 'semantic_hybrid',
    top_k: 10,
    total_results: 1,
    took_ms: 3.2,
    results: [
      {
        rank: 1,
        doc_id: 2,
        title: 'Binary Search Trees Overview',
        score: 35.12,
        category: 'Data Structures',
        snippet: 'Binary search trees maintain sorted order for fast lookup.',
      },
    ],
  };

  const mockWeakQuerySearchSuccess: SearchResponse = {
    query: 'tree',
    ranker: 'semantic_hybrid',
    top_k: 10,
    total_results: 1,
    took_ms: 2.1,
    results: [
      {
        rank: 1,
        doc_id: 1,
        title: 'Binary Search Algorithm',
        score: 10.0,
        category: 'Algorithms',
        snippet: 'Binary search tree overview.',
      },
    ],
    query_analysis: {
      original_query: 'tree',
      normalized_query: 'tree',
      tokens: ['tree'],
      detected_terms: ['tree'],
      query_type: 'broad',
      is_weak_query: true,
      feedback_message: "Your query 'tree' is very broad. Consider adding technical details.",
    },
  };

  const mockSuggestions: SuggestionResponse = {
    query: 'virtual',
    suggestions: ['Virtual Memory Paging', 'Virtual Machine Architecture'],
    count: 2,
  };

  beforeEach(() => {
    vi.resetAllMocks();
    localStorage.clear();
    window.history.pushState({}, '', '/');
    vi.mocked(searchApi.fetchHealth).mockResolvedValue(mockHealthSuccess);
    vi.mocked(searchApi.search).mockResolvedValue(mockSearchSuccess);
    vi.mocked(searchApi.fetchSuggestions).mockResolvedValue(mockSuggestions);
    vi.mocked(searchApi.fetchDocumentStats).mockResolvedValue({
      total_documents: 301,
      categories: ['Algorithms', 'Data Structures'],
    });
    vi.mocked(searchApi.fetchDocumentById).mockResolvedValue({
      doc_id: 1,
      title: 'Binary Search Algorithm',
      content: 'Full binary search explanation covering O(log n) midpoint halving.',
      category: 'Algorithms',
      word_count: 9,
      metadata: { category: 'Algorithms' },
    });
    vi.mocked(searchApi.createDocument).mockResolvedValue({
      doc_id: 302,
      title: 'Raft Consensus Notes',
      category: 'Systems',
      word_count: 8,
      total_documents: 302,
      message: 'Document #302 indexed and ready for search.',
    });
    vi.mocked(searchApi.compareRankers).mockResolvedValue({
      query: 'binary search',
      top_k: 10,
      overlap_count: 1,
      jaccard_at_k: 0.5,
      shared_doc_ids: [1],
      left: {
        ranker: 'bm25',
        took_ms: 1.4,
        total_results: 1,
        results: [
          {
            rank: 1,
            doc_id: 1,
            title: 'Binary Search Algorithm',
            score: 12.4,
            category: 'Algorithms',
            snippet: 'Classic BM25 match.',
          },
        ],
      },
      right: {
        ranker: 'quality_adaptive_ranker',
        took_ms: 4.1,
        total_results: 2,
        results: [
          {
            rank: 1,
            doc_id: 2,
            title: 'Binary Search Trees Overview',
            score: 0.91,
            category: 'Data Structures',
            snippet: 'Semantic top match.',
            rank_delta: null,
          },
          {
            rank: 2,
            doc_id: 1,
            title: 'Binary Search Algorithm',
            score: 0.87,
            category: 'Algorithms',
            snippet: 'Promoted/demoted rank comparison.',
            rank_delta: -1,
          },
        ],
      },
    });
  });

  const findTitleElement = (titleText: string = 'Binary Search Algorithm') =>
    screen.getByText(
      (_, element) => element?.tagName.toLowerCase() === 'a' && element.textContent?.includes(titleText) === true
    );

  it('1. renders Tarık Search branding and search input field', () => {
    render(<App />);
    expect(screen.getAllByText('Tarık Search').length).toBeGreaterThan(0);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    expect(input).toBeInTheDocument();
    expect(input).not.toBeDisabled();
  });

  it('2. renders search button', () => {
    render(<App />);
    const button = screen.getByRole('button', { name: /Submit search/i });
    expect(button).toBeInTheDocument();
  });

  it('3. renders ranker selection option dropdown', () => {
    render(<App />);
    const select = screen.getByLabelText(/Select ranking model/i);
    expect(select).toBeInTheDocument();
    expect(screen.getByText('BM25 + Metadata Boost')).toBeInTheDocument();
  });

  it('4. does not trigger API search when query is empty', () => {
    render(<App />);
    const button = screen.getByRole('button', { name: /Submit search/i });
    expect(button).toBeDisabled();
    fireEvent.click(button);
    expect(searchApi.search).not.toHaveBeenCalled();
  });

  it('5. renders search results when query is submitted', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'binary search' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(findTitleElement()).toBeInTheDocument();
    });

    expect(screen.getByText('Document #1')).toBeInTheDocument();
    expect(screen.getByText('Score: 41.2773')).toBeInTheDocument();
    expect(screen.getByText('Algorithms')).toBeInTheDocument();
  });

  it('6. BUG FIX: clears search input, results, error state, and removes q parameter from URL when clear button is clicked', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    // Submit search
    fireEvent.change(input, { target: { value: 'binary search' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(findTitleElement()).toBeInTheDocument();
    });

    expect(window.location.search).toContain('q=binary+search');

    // Click Clear (X) button
    const clearBtn = screen.getByRole('button', { name: /Clear search/i });
    expect(clearBtn).toBeInTheDocument();

    await act(async () => {
      fireEvent.click(clearBtn);
    });

    // Verify input is empty
    expect(screen.getByPlaceholderText(/Search algorithms, data structures/i)).toHaveValue('');

    // Verify results are cleared and homepage landing returns
    expect(screen.queryByText('Score: 41.2773')).not.toBeInTheDocument();
    expect(screen.getByText('Search through 301 computer science technical documents')).toBeInTheDocument();

    // Verify URL q parameter is removed
    expect(window.location.search).not.toContain('q=');
  });

  it('7. renders loading state during search', async () => {
    let resolveSearch!: (val: SearchResponse) => void;
    const pendingPromise = new Promise<SearchResponse>((resolve) => {
      resolveSearch = resolve;
    });
    vi.mocked(searchApi.search).mockImplementationOnce(() => pendingPromise);

    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'binary' } });
    fireEvent.click(button);

    expect(screen.getByLabelText('Searching')).toBeInTheDocument();

    await act(async () => {
      resolveSearch(mockSearchSuccess);
      await pendingPromise;
    });

    await waitFor(() => {
      expect(findTitleElement()).toBeInTheDocument();
    });
  });

  it('8. renders error state on search failure with retry button', async () => {
    vi.mocked(searchApi.search).mockImplementationOnce(() =>
      Promise.reject(new Error('Network error connecting to API'))
    );

    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'failing query' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText('Search Service Unavailable')).toBeInTheDocument();
    });

    expect(screen.getByText('Network error connecting to API')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Retry connection/i })).toBeInTheDocument();
  });

  it('9. renders no results state when 0 matches are returned', async () => {
    const mockEmptyResponse: SearchResponse = {
      query: 'nonexistentquery',
      ranker: 'semantic_hybrid',
      top_k: 10,
      total_results: 0,
      took_ms: 1.2,
      results: [],
    };
    vi.mocked(searchApi.search).mockResolvedValueOnce(mockEmptyResponse);

    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'nonexistentquery' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText(/No results found for/i)).toBeInTheDocument();
    });
  });

  it('10. highlights search terms in result title and snippet with mark elements', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'binary search' } });
    fireEvent.click(button);

    await waitFor(() => {
      const highlights = screen.getAllByText(/Binary|Search/i);
      expect(highlights.some((el) => el.tagName.toLowerCase() === 'mark')).toBe(true);
    });
  });

  it('11. updates URL query state on search execution', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'dijkstra' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(window.location.search).toContain('q=dijkstra');
    });
  });

  it('12. REGRESSION TEST: input remains editable and handles Backspace/editing after search without reverting to old query', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i) as HTMLInputElement;
    const button = screen.getByRole('button', { name: /Submit search/i });

    // Step 1: Type initial query and submit
    fireEvent.change(input, { target: { value: 'binary search algorithm' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(findTitleElement()).toBeInTheDocument();
    });

    // Verify input value is preserved and enabled after search
    const headerInput = screen.getByPlaceholderText(/Search algorithms, data structures/i) as HTMLInputElement;
    expect(headerInput).toHaveValue('binary search algorithm');
    expect(headerInput).not.toBeDisabled();

    // Step 2: Backspace / edit text (change value to "binary search")
    fireEvent.change(headerInput, { target: { value: 'binary search' } });
    expect(headerInput).toHaveValue('binary search');

    // Step 3: Type new characters ("binary search trees")
    fireEvent.change(headerInput, { target: { value: 'binary search trees' } });
    expect(headerInput).toHaveValue('binary search trees');
  });

  it('13. REGRESSION TEST: user can submit a second search with modified query', async () => {
    vi.mocked(searchApi.search)
      .mockResolvedValueOnce(mockSearchSuccess)
      .mockResolvedValueOnce(mockSecondSearchSuccess);

    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    // Initial search
    fireEvent.change(input, { target: { value: 'binary search' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(findTitleElement('Binary Search Algorithm')).toBeInTheDocument();
    });

    // Modify query and submit second search
    const headerInput = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const form = headerInput.closest('form')!;

    fireEvent.change(headerInput, { target: { value: 'binary search trees' } });
    fireEvent.submit(form);

    await waitFor(() => {
      expect(findTitleElement('Binary Search Trees Overview')).toBeInTheDocument();
    });

    expect(screen.getByText('Data Structures')).toBeInTheDocument();
  });

  it('14. PHASE 17: toggles collapsible "Why this result?" match explanation accordion', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'binary search' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(findTitleElement()).toBeInTheDocument();
    });

    const toggleBtn = screen.getByRole('button', { name: /Why this result/i });
    expect(toggleBtn).toBeInTheDocument();

    fireEvent.click(toggleBtn);

    expect(screen.getByText(/Strong semantic match/i)).toBeInTheDocument();
    expect(screen.getByText(/Semantic Match \(82\.0%\)/i)).toBeInTheDocument();
    expect(screen.getByText('Title Match')).toBeInTheDocument();
  });

  it('15. PHASE 17: displays weak query feedback warning banner when provided', async () => {
    vi.mocked(searchApi.search).mockResolvedValueOnce(mockWeakQuerySearchSuccess);

    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'tree' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(screen.getByRole('alert')).toBeInTheDocument();
      expect(screen.getByText(/Your query 'tree' is very broad/i)).toBeInTheDocument();
    });
  });

  it('16. PHASE 17: fetches and renders autocomplete suggestions when typing in search input', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);

    fireEvent.focus(input);
    fireEvent.change(input, { target: { value: 'virtual' } });

    await waitFor(() => {
      expect(searchApi.fetchSuggestions).toHaveBeenCalledWith('virtual', 5);
    });

    await waitFor(() => {
      expect(screen.getByText('Virtual Memory Paging')).toBeInTheDocument();
      expect(screen.getByText('Virtual Machine Architecture')).toBeInTheDocument();
    });
  });

  it('17. opens Document Reader modal with full document content when clicking a search result title', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'binary search' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(findTitleElement()).toBeInTheDocument();
    });

    fireEvent.click(findTitleElement());

    await waitFor(() => {
      expect(searchApi.fetchDocumentById).toHaveBeenCalledWith(1);
      expect(screen.getByRole('dialog', { name: /Document Reader/i })).toBeInTheDocument();
      expect(screen.getByText(/midpoint halving/i)).toBeInTheDocument();
    });
  });

  it('18. opens Add Document modal, indexes a live document, and updates document count', async () => {
    render(<App />);

    fireEvent.click(screen.getByRole('button', { name: /Add document/i }));
    expect(screen.getByRole('dialog', { name: /Add Document to Index/i })).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText(/Title/i), {
      target: { value: 'Raft Consensus Notes' },
    });
    fireEvent.change(screen.getByLabelText(/Content/i), {
      target: { value: 'Leader election and log replication for fault tolerant systems.' },
    });

    fireEvent.click(screen.getByRole('button', { name: /Index Document/i }));

    await waitFor(() => {
      expect(searchApi.createDocument).toHaveBeenCalledTimes(1);
      expect(screen.getByText(/Document #302 indexed/i)).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole('button', { name: /Close modal/i }));

    expect(
      screen.getByText('Search through 302 computer science technical documents')
    ).toBeInTheDocument();
  });

  it('19. includes Quality Adaptive (Phase 21) ranker option in RankerSelector', () => {
    render(<App />);
    expect(screen.getByText('Quality Adaptive (Phase 21)')).toBeInTheDocument();
  });

  it('20. toggles Compare Rankers split-view with Jaccard@K metrics and rank delta badges', async () => {
    render(<App />);
    const input = screen.getByPlaceholderText(/Search algorithms, data structures/i);
    const button = screen.getByRole('button', { name: /Submit search/i });

    fireEvent.change(input, { target: { value: 'binary search' } });
    fireEvent.click(button);

    await waitFor(() => {
      expect(findTitleElement()).toBeInTheDocument();
    });

    fireEvent.click(screen.getByRole('button', { name: /Compare rankers/i }));

    await waitFor(() => {
      expect(searchApi.compareRankers).toHaveBeenCalledWith(
        'binary search',
        'bm25',
        'quality_adaptive_ranker',
        10
      );
      expect(screen.getByTestId('compare-summary-strip')).toBeInTheDocument();
      expect(screen.getByText(/50\.0%/)).toBeInTheDocument();
      expect(screen.getByText('NEW')).toBeInTheDocument();
    });
  });
});
