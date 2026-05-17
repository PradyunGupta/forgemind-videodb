export function ReplayModal({ streamUrl, onClose }) {
  if (!streamUrl) return null;

  return (
    <div className="replay-modal" onClick={onClose}>
      <div className="replay-modal__content" onClick={(e) => e.stopPropagation()}>
        <button className="replay-modal__close" onClick={onClose}>
          ✕
        </button>
        <video
          className="replay-modal__video"
          src={streamUrl}
          controls
          autoPlay
        />
      </div>
    </div>
  );
}
