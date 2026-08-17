import React from 'react';

/**
 * Safely highlights query terms within a given text string using React JSX nodes.
 * Avoids dangerouslySetInnerHTML to prevent XSS vulnerabilities.
 */
export function highlightQueryTerms(text: string, query: string): React.ReactNode {
  if (!text) return text;
  if (!query || !query.trim()) return text;

  // Extract individual query terms, removing Boolean operators and phrase quotes
  const terms = query
    .replace(/["()]/g, ' ')
    .split(/\s+/)
    .map((t) => t.trim().toLowerCase())
    .filter((t) => t.length > 0 && !['and', 'or', 'not'].includes(t));

  if (terms.length === 0) return text;

  // Escape special regex characters in terms
  const escapedTerms = terms.map((t) => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  // Regex pattern matching any of the query terms (word boundary preferred if alphanumeric)
  const pattern = new RegExp(`(${escapedTerms.join('|')})`, 'gi');

  const parts = text.split(pattern);

  return (
    <>
      {parts.map((part, index) => {
        const isMatched = terms.includes(part.toLowerCase());
        if (isMatched) {
          return (
            <mark key={index} className="search-highlight">
              {part}
            </mark>
          );
        }
        return <span key={index}>{part}</span>;
      })}
    </>
  );
}
