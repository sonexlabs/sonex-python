from __future__ import annotations

from pathlib import Path
from typing import BinaryIO

from .client import SonexClient
from .models import Voice


class Voices:
    """Voice management operations."""

    def __init__(self, client: SonexClient) -> None:
        self._client = client

    def list(self) -> list[Voice]:
        """Return all voices available to the account."""

        response = self._client.request(
            "GET",
            "/v1/voices",
        )

        data = response.json()

        return [Voice.model_validate(item) for item in data]

    def get(self, voice_id: str) -> Voice:
        """Return details for a specific voice."""

        response = self._client.request(
            "GET",
            f"/v1/voices/{voice_id}",
        )

        return Voice.model_validate(response.json())

    def clone(
        self,
        name: str,
        *,
        file: str | Path | BinaryIO | None = None,
        audio_url: str | None = None,
    ) -> Voice:
        """
        Clone a voice from reference audio.

        Exactly one of `file` or `audio_url` must be provided.
        """

        if not name:
            raise ValueError("name is required")

        if (file is None) == (audio_url is None):
            raise ValueError(
                "Exactly one of file or audio_url must be provided"
            )

        if audio_url is not None:
            response = self._client.request(
                "POST",
                "/v1/voices/clone",
                data={
                    "name": name,
                    "audio_url": audio_url,
                },
            )

            return Voice.model_validate(response.json())

        file_handle = None
        should_close = False

        try:
            if isinstance(file, (str, Path)):
                file_handle = open(file, "rb")
                should_close = True
            else:
                file_handle = file

            response = self._client.request(
                "POST",
                "/v1/voices/clone",
                files={
                    "file": file_handle,
                },
                data={
                    "name": name,
                },
            )

            return Voice.model_validate(response.json())

        finally:
            if should_close and file_handle is not None:
                file_handle.close()

    def delete(self, voice_id: str) -> str:
        """Delete a tenant's cloned voice."""

        response = self._client.request(
            "DELETE",
            f"/v1/voices/{voice_id}",
        )

        data = response.json()

        return data["deleted"]