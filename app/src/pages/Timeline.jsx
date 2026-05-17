import { useState, useEffect } from 'react';
import { EpisodeCard } from '../components/EpisodeCard';
import { ReplayModal } from '../components/ReplayModal';
import { getEpisodes, getEpisodeReplay } from '../api';

const USER_ID = 'default-user';

export function Timeline() {
  const [episodes, setEpisodes] = useState([]);
  const [replayUrl, setReplayUrl] = useState(null);

  useEffect(() => {
    getEpisodes(USER_ID, 50)
      .then((d) => setEpisodes(d.episodes || []))
      .catch(console.error);
  }, []);

  async function handleEpisodeClick(episode) {
    try {
      const data = await getEpisodeReplay(episode.id);
      if (data.stream_url) setReplayUrl(data.stream_url);
    } catch (err) {
      console.error('Failed to get replay:', err);
    }
  }

  return (
    <div className="page timeline">
      <h1>Memory Timeline</h1>
      {episodes.length === 0 ? (
        <p className="empty-state">No episodes yet. Start a capture session to create memories.</p>
      ) : (
        <div className="episode-list">
          {episodes.map((ep) => (
            <EpisodeCard
              key={ep.id}
              episode={ep}
              onClick={() => handleEpisodeClick(ep)}
            />
          ))}
        </div>
      )}
      <ReplayModal streamUrl={replayUrl} onClose={() => setReplayUrl(null)} />
    </div>
  );
}
