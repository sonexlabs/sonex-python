from __future__ import annotations

from pathlib import Path

import httpx

from .client import SonexClient


class STT:
    """Speech-to-text operations."""

    def __init__(self, client: SonexClient) -> None:
        self._client = client

    def transcribe(
        self,
        *,
        file: str | Path,
    ) -> httpx.Response:
        """Transcribe a WAV audio recording."""

        audio_bytes = Path(file).read_bytes()

        return self._client.request(
            "POST",
            "/v1/transcribe",
            headers={
                "Content-Type": "audio/wav",
            },
            content=audio_bytes,
        )