from __future__ import annotations

from .billing import Billing
from .client import SonexClient
from .speech import Speech
from .voices import Voices
from .stt import STT
from .chat import Chat


class Sonex(SonexClient):
    """Official Python SDK for SonexLabs."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = "https://api.sonexlabs.com",
        timeout: float = 30.0,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        )

        self.speech = Speech(self)
        self.voices = Voices(self)
        self.billing = Billing(self)
        self.stt = STT(self)
        self.chat = Chat(self)


__all__ = [
    "Sonex",
    "SonexClient",
]