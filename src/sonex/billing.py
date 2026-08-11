from __future__ import annotations

from .client import SonexClient
from .models import Balance


class Billing:
    """Billing and account balance operations."""

    def __init__(self, client: SonexClient) -> None:
        self._client = client

    def balance(self) -> Balance:
        """Return the current account balance and service credits."""

        response = self._client.request(
            "GET",
            "/v1/balance",
        )

        return Balance.model_validate(response.json())