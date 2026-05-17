import { useEffect, useRef } from 'react';

const TYPE_COLORS = {
  debugging: '#ef4444',
  research: '#3b82f6',
  architecture: '#a855f7',
  coding: '#22c55e',
};

export function ResumeCard({ data }) {
  const audioRef = useRef(null);

  useEffect(() => {
    // Auto-play voice narration on mount
    if (data?.voice_url) {
      const audio = new Audio(data.voice_url);
      audioRef.current = audio;
      audio.play().catch(() => {});
    }
    return () => {
      if (audioRef.current) {
        audioRef.current.pause();
      }
    };
  }, [data?.voice_url]);

  if (!data || data.message) {
    return (
      <div className="resume-card resume-card--empty">
        <p>{data?.message || 'No previous sessions found. Start capturing to begin.'}</p>
      </div>
    );
  }

  const badgeColor = TYPE_COLORS[data.episode_type] || '#6b7280';
  const isPlayerUrl = data.replay_url && (data.replay_url.includes('player.videodb.io') || data.replay_url.includes('/watch'));

  return (
    <div className="resume-card">
      <div className="resume-card__header">
        <h2 className="resume-card__title">{data.title}</h2>
        <span
          className="badge"
          style={{ backgroundColor: badgeColor }}
        >
          {data.episode_type}
        </span>
      </div>
      <p className="resume-card__summary">{data.summary}</p>
      {data.technologies?.length > 0 && (
        <div className="resume-card__tech">
          {data.technologies.map((tech, i) => (
            <span key={i} className="tech-badge">{tech}</span>
          ))}
        </div>
      )}
      {data.replay_url && (
        isPlayerUrl ? (
          <iframe
            className="resume-card__video"
            src={data.replay_url}
            allow="autoplay; fullscreen"
            allowFullScreen
            style={{ border: 'none', width: '100%', height: '300px', borderRadius: '8px' }}
          />
        ) : (
          <video
            className="resume-card__video"
            src={data.replay_url}
            controls
            muted
          />
        )
      )}
    </div>
  );
}
