from __future__ import annotations

from typing import Any

import httpx

from .exceptions import (
    AuthenticationError,
    InsufficientBalanceError,
    NotFoundError,
    RateLimitError,
    SonexAPIError,
    ValidationError,
)

DEFAULT_BASE_URL = "https://api.sonexlabs.com"


class SonexClient:
    """Low-level HTTP client for the SonexLabs API."""

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required")

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        self._client = httpx.Client(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
            },
            timeout=timeout,
        )

    def request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> httpx.Response:
        """Send a request to the Sonex API and handle API errors."""

        response = self._client.request(
            method=method,
            url=path,
            **kwargs,
        )

        if response.is_success:
            return response

        self._raise_for_status(response)

        return response

    def stream(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ):
        """Return a streaming response context manager."""

        return self._client.stream(
            method=method,
            url=path,
            **kwargs,
        )

    def _raise_for_status(self, response: httpx.Response) -> None:
        """Convert API error responses into SDK exceptions."""

        status_code = response.status_code

        try:
            data = response.json()
        except ValueError:
            data = {}

        error = data.get("error")
        message = data.get("message")

        if not message:
            message = response.text or "Sonex API request failed"

        if status_code == 401:
            raise AuthenticationError(
                message=message,
                status_code=status_code,
                error=error,
                response=response,
            )

        if status_code == 402:
            raise InsufficientBalanceError(
                message=message,
                status_code=status_code,
                error=error,
                response=response,
            )

        if status_code == 404:
            raise NotFoundError(
                message=message,
                status_code=status_code,
                error=error,
                response=response,
            )

        if status_code == 422:
            raise ValidationError(
                message=message,
                status_code=status_code,
                error=error,
                response=response,
            )

        if status_code == 429:
            retry_after_header = response.headers.get("Retry-After")

            try:
                retry_after = (
                    int(retry_after_header)
                    if retry_after_header is not None
                    else None
                )
            except ValueError:
                retry_after = None

            raise RateLimitError(
                message=message,
                status_code=status_code,
                retry_after=retry_after,
                error=error,
                response=response,
            )

        raise SonexAPIError(
            message=message,
            status_code=status_code,
            error=error,
            response=response,
        )

    def close(self) -> None:
        """Close the underlying HTTP client."""

        self._client.close()

    def __enter__(self) -> "SonexClient":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()