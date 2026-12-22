import { useState, type FormEvent } from "react";

import { searchChunks } from "../api";
import type { DocumentRecord, SearchResult } from "../types";

interface SearchPanelProps {
  documents: DocumentRecord[];
}

export function SearchPanel({ documents }: SearchPanelProps) {
  const [query, setQuery] = useState("");
  const [documentId, setDocumentId] = useState("");
  const [results, setResults] = useState<SearchResult[] | null>(null);
  const [searching, setSearching] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const searchable = documents.filter((doc) => doc.status === "completed");
  const selectedId = searchable.some((doc) => doc.id === documentId) ? documentId : "";

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = query.trim();
    if (!trimmed) {
      return;
    }

    setSearching(true);
    setError(null);
    try {
      setResults(await searchChunks(trimmed, selectedId || undefined));
    } catch (err) {
      setResults(null);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setSearching(false);
    }
  }

  return (
    <>
      <form className="search-form" onSubmit={handleSubmit}>
        <input
          type="search"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="Search your documents"
          aria-label="Search query"
        />
        <select
          value={selectedId}
          onChange={(event) => setDocumentId(event.target.value)}
          aria-label="Filter by document"
        >
          <option value="">All documents</option>
          {searchable.map((doc) => (
            <option key={doc.id} value={doc.id}>
              {doc.filename}
            </option>
          ))}
        </select>
        <button type="submit" disabled={!query.trim() || searching}>
          {searching ? "Searching…" : "Search"}
        </button>
      </form>

      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}

      {results !== null && results.length === 0 && (
        <p className="empty">
          No matching passages. Every word must appear in a passage, so try fewer words.
        </p>
      )}

      {results !== null && results.length > 0 && (
        <ol className="search-results">
          {results.map((result) => (
            <li key={result.chunk_id}>
              <div className="result-source">
                <strong>{result.filename}</strong>
                <span>page {result.page_number}</span>
                <span className="result-score">score {result.score.toFixed(3)}</span>
              </div>
              <p>{result.content}</p>
            </li>
          ))}
        </ol>
      )}
    </>
  );
}