export function SearchResult({ result }) {
  const isPlayerUrl = result.stream_url && (result.stream_url.includes('player.videodb.io') || result.stream_url.includes('/watch'));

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
        isPlayerUrl ? (
          <iframe
            className="search-result__video"
            src={result.stream_url}
            allow="autoplay; fullscreen"
            allowFullScreen
            style={{ border: 'none', width: '100%', height: '200px', borderRadius: '8px' }}
          />
        ) : (
          <video
            className="search-result__video"
            src={result.stream_url}
            controls
            muted
          />
        )
      )}
    </div>
  );
}
