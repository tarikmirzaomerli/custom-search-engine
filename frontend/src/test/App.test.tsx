import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import { describe, it, expect, vi, beforeEach } from 'vitest';
import App from '../App';
import * as searchApi from '../api/searchApi';
import type { SearchResponse, HealthResponse } from '../types/search';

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
      },
    ],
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

  beforeEach(() => {
    vi.resetAllMocks();
    localStorage.clear();
    window.history.pushState({}, '', '/');
    vi.mocked(searchApi.fetchHealth).mockResolvedValue(mockHealthSuccess);
    vi.mocked(searchApi.search).mockResolvedValue(mockSearchSuccess);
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
});
