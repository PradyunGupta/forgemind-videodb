const SUGGESTIONS = [
  'Where did Redis auth fail?',
  'What was I doing before lunch?',
  'When did websocket reconnect break?',
  'Show me Docker setup steps',
];

export function SearchBar({ query, setQuery, onSearch }) {
  return (
    <div className="search-bar">
      <div className="search-bar__input-row">
        <input
          type="text"
          className="search-bar__input"
          placeholder="Search your memory..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') onSearch();
          }}
        />
        <button className="search-bar__btn" onClick={onSearch}>
          Search
        </button>
      </div>
      <div className="search-bar__suggestions">
        {SUGGESTIONS.map((s, i) => (
          <button
            key={i}
            className="search-bar__pill"
            onClick={() => {
              setQuery(s);
              onSearch(s);
            }}
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  );
}
