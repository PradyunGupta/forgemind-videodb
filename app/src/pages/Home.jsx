import { useState, useEffect } from 'react';
import { ResumeCard } from '../components/ResumeCard';
import { EpisodeCard } from '../components/EpisodeCard';
import { ReplayModal } from '../components/ReplayModal';
import { useCapture } from '../hooks/useCapture';
import { getResume, getEpisodes, getEpisodeReplay } from '../api';

const USER_ID = 'pradyun';

export function Home() {
  const [resumeData, setResumeData] = useState(null);
  const [recentEpisodes, setRecentEpisodes] = useState([]);
  const [replayUrl, setReplayUrl] = useState(null);
  const { isRecording, startCapture, stopCapture } = useCapture(USER_ID);

  useEffect(() => {
    getResume(USER_ID).then(setResumeData).catch(console.error);
    getEpisodes(USER_ID, 3).then((d) => setRecentEpisodes(d.episodes || [])).catch(console.error);
  }, []);

  async function handleEpisodeClick(episode) {
    // Use the stream_url directly from the episode if available
    if (episode.stream_url) {
      setReplayUrl(episode.stream_url);
      return;
    }
    try {
      const data = await getEpisodeReplay(episode.id);
      if (data.stream_url) setReplayUrl(data.stream_url);
    } catch (err) {
      console.error('Failed to get replay:', err);
    }
  }

  return (
    <div className="page home">
      <ResumeCard data={resumeData} />

      <div className="home__actions">
        <button
          className={`btn btn--capture ${isRecording ? 'btn--stop' : ''}`}
          onClick={isRecording ? stopCapture : startCapture}
        >
          {isRecording ? '■ Stop Capturing' : '● Start Capturing'}
        </button>
      </div>

      {recentEpisodes.length > 0 && (
        <section className="home__recent">
          <h2>Recent Episodes</h2>
          <div className="episode-grid">
            {recentEpisodes.map((ep) => (
              <EpisodeCard
                key={ep.id}
                episode={ep}
                onClick={() => handleEpisodeClick(ep)}
              />
            ))}
          </div>
        </section>
      )}

      <ReplayModal streamUrl={replayUrl} onClose={() => setReplayUrl(null)} />
    </div>
  );
}
