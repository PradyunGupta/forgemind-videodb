/**
 * ForgeMind API client.
 * All fetch calls to the backend go through this module.
 */

const BASE_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';

export async function startCapture(userId) {
  const res = await fetch(`${BASE_URL}/capture/start?user_id=${encodeURIComponent(userId)}`, {
    method: 'POST',
  });
  return res.json();
}

export async function stopCapture(sessionId, userId) {
  const res = await fetch(`${BASE_URL}/capture/stop?session_id=${encodeURIComponent(sessionId)}&user_id=${encodeURIComponent(userId)}`, {
    method: 'POST',
  });
  return res.json();
}

export async function getEpisodes(userId, limit = 20) {
  const res = await fetch(`${BASE_URL}/episodes?user_id=${encodeURIComponent(userId)}&limit=${limit}`);
  return res.json();
}

export async function getEpisode(episodeId) {
  const res = await fetch(`${BASE_URL}/episodes/${encodeURIComponent(episodeId)}`);
  return res.json();
}

export async function getEpisodeReplay(episodeId) {
  const res = await fetch(`${BASE_URL}/episodes/${encodeURIComponent(episodeId)}/replay`);
  return res.json();
}

export async function searchEpisodes(query, userId) {
  const res = await fetch(`${BASE_URL}/search?q=${encodeURIComponent(query)}&user_id=${encodeURIComponent(userId)}`);
  return res.json();
}

export async function getResume(userId) {
  const res = await fetch(`${BASE_URL}/resume?user_id=${encodeURIComponent(userId)}`);
  return res.json();
}
