export function SearchResult({ result }) {
  return (
    <div className="search-result">
      <p className="search-result__text">{result.text}</p>
      <div className="search-result__meta">
        <span className="search-result__time">
          {result.start != null ? `${result.start.toFixed(1)}s – ${result.end.toFixed(1)}s` : ''}
        </span>
        {result.score != null && (
          <span className="search-result__score">
            Score: {(result.score * 100).toFixed(0)}%
          </span>
        )}
      </div>
      {result.stream_url && (
        <video
          className="search-result__video"
          src={result.stream_url}
          controls
          muted
        />
      )}
    </div>
  );
}
