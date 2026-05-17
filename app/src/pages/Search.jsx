import { SearchBar } from '../components/SearchBar';
import { SearchResult } from '../components/SearchResult';
import { useSearch } from '../hooks/useSearch';

const USER_ID = 'default-user';

export function Search() {
  const { query, setQuery, results, loading, search } = useSearch(USER_ID);

  return (
    <div className="page search-page">
      <h1>Search Your Memory</h1>
      <SearchBar query={query} setQuery={setQuery} onSearch={search} />
      
      {loading && <p className="loading">Searching...</p>}
      
      {!loading && results.length > 0 && (
        <div className="search-results">
          {results.map((r, i) => (
            <SearchResult key={i} result={r} />
          ))}
        </div>
      )}
      
      {!loading && query && results.length === 0 && (
        <p className="empty-state">No results found for "{query}"</p>
      )}
    </div>
  );
}
