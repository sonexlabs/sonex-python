from __future__ import annotations

from typing import Any

import httpx

from .client import SonexClient


class Completions:
    """Chat completion operations."""

    def __init__(self, client: SonexClient) -> None:
        self._client = client

    def create(
        self,
        *,
        messages: list[dict[str, Any]],
        model: str = "vyas",
        max_tokens: int | None = None,
    ) -> httpx.Response:

        payload = {
            "model": model,
            "messages": messages,
        }

        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        return self._client.request(
            "POST",
            "/v1/chat/completions",
            json=payload,
        )


class Chat:
    """Chat-related operations."""

    def __init__(self, client: SonexClient) -> None:
        self.completions = Completions(client)