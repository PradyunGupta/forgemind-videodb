export function ReplayModal({ streamUrl, onClose }) {
  if (!streamUrl) return null;

  // VideoDB player URLs are HTML pages — use iframe
  const isPlayerUrl = streamUrl.includes('player.videodb.io') || streamUrl.includes('/watch');

  return (
    <div className="replay-modal" onClick={onClose}>
      <div className="replay-modal__content" onClick={(e) => e.stopPropagation()}>
        <button className="replay-modal__close" onClick={onClose}>
          ✕
        </button>
        {isPlayerUrl ? (
          <iframe
            className="replay-modal__video"
            src={streamUrl}
            allow="autoplay; fullscreen"
            allowFullScreen
            style={{ border: 'none', width: '100%', height: '60vh', borderRadius: '8px' }}
          />
        ) : (
          <video
            className="replay-modal__video"
            src={streamUrl}
            controls
            autoPlay
          />
        )}
      </div>
    </div>
  );
}
