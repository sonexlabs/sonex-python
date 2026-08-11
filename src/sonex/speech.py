from __future__ import annotations

from collections.abc import Iterator

from .client import SonexClient


class Speech:
    """Text-to-speech operations."""

    def __init__(self, client: SonexClient) -> None:
        self._client = client

    def create(
        self,
        text: str,
        voice_id: str | None = None,
        *,
        language: str = "auto",
        speed: float = 1.0,
        output_format: str = "wav",
    ) -> bytes:
        """Synthesize text and return the generated audio bytes."""

        payload = {
            "text": text,
            "language": language,
            "speed": speed,
            "output_format": output_format,
        }

        if voice_id is not None:
            payload["voice_id"] = voice_id

        response = self._client.request(
            "POST",
            "/v1/speech",
            json=payload,
            headers={
                "Accept": _audio_accept_header(output_format),
            },
        )

        return response.content

    def stream(
        self,
        text: str,
        voice_id: str | None = None,
        *,
        language: str = "auto",
        speed: float = 1.0,
    ) -> Iterator[bytes]:
        """Stream generated WAV audio chunks."""

        payload = {
            "text": text,
            "language": language,
            "speed": speed,
        }

        if voice_id is not None:
            payload["voice_id"] = voice_id

        with self._client.stream(
            "POST",
            "/v1/speech/stream",
            json=payload,
            headers={
                "Accept": "audio/wav",
            },
        ) as response:
            if not response.is_success:
                self._client._raise_for_status(response)

            for chunk in response.iter_bytes():
                if chunk:
                    yield chunk


def _audio_accept_header(output_format: str) -> str:
    formats = {
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "ogg": "audio/ogg",
    }

    try:
        return formats[output_format]
    except KeyError:
        raise ValueError(
            "output_format must be one of: wav, mp3, ogg"
        ) from None