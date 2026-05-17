import { useState } from 'react';
import { startCapture as apiStart, stopCapture as apiStop } from '../api';

export function useCapture(userId) {
  const [isRecording, setIsRecording] = useState(false);
  const [sessionId, setSessionId] = useState(null);

  async function startCapture() {
    const data = await apiStart(userId);
    setSessionId(data.session_id);
    setIsRecording(true);
    return data;
  }

  async function stopCapture() {
    if (!sessionId) return;
    const data = await apiStop(sessionId, userId);
    setIsRecording(false);
    setSessionId(null);
    return data;
  }

  return { isRecording, sessionId, startCapture, stopCapture };
}
