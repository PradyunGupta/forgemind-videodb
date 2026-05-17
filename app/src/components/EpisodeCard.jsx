const TYPE_COLORS = {
  debugging: '#ef4444',
  research: '#3b82f6',
  architecture: '#a855f7',
  coding: '#22c55e',
};

export function EpisodeCard({ episode, onClick }) {
  const badgeColor = TYPE_COLORS[episode.episode_type] || '#6b7280';
  const time = episode.created_at
    ? new Date(episode.created_at).toLocaleString()
    : '';

  return (
    <div className="episode-card" onClick={onClick}>
      <div className="episode-card__header">
        <span
          className="badge"
          style={{ backgroundColor: badgeColor }}
        >
          {episode.episode_type}
        </span>
        <span className="episode-card__time">{time}</span>
      </div>
      <h3 className="episode-card__title">{episode.title}</h3>
      {episode.technologies?.length > 0 && (
        <div className="episode-card__tech">
          {episode.technologies.map((tech, i) => (
            <span key={i} className="tech-badge">{tech}</span>
          ))}
        </div>
      )}
    </div>
  );
}
