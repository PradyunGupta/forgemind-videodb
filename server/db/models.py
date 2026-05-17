from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Episode:
    id: str
    user_id: str
    created_at: str
    video_id: Optional[str] = None
    episode_type: Optional[str] = None
    title: Optional[str] = None
    summary: Optional[str] = None
    key_moments: list = field(default_factory=list)
    technologies: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    stream_url: Optional[str] = None
    key_moment_start: Optional[float] = None
    key_moment_end: Optional[float] = None


@dataclass
class ErrorEvent:
    id: str
    timestamp: float
    description: str
    episode_id: Optional[str] = None
    rtstream_id: Optional[str] = None


@dataclass
class TranscriptChunk:
    id: str
    session_id: str
    text: str
    timestamp: float
    is_final: bool = False
