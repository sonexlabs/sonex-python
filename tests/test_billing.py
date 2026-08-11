import httpx

from sonex.billing import Billing
from sonex.client import SonexClient
from sonex.models import Balance


def test_get_balance(monkeypatch):
    client = SonexClient(api_key="test-key")
    billing = Billing(client)

    def mock_request(method, url, **kwargs):
        assert method == "GET"
        assert url == "/v1/balance"

        return httpx.Response(
            200,
            json={
                "wallet": {
                    "balance": 5.25,
                    "currency": "USD",
                },
                "credits": [
                    {
                        "service": "tts",
                        "available": 50000,
                        "next_expiry": None,
                    }
                ],
            },
        )

    monkeypatch.setattr(client, "request", mock_request)

    result = billing.balance()

    assert isinstance(result, Balance)
    assert result.wallet.balance == 5.25
    assert result.wallet.currency == "USD"
    assert result.credits[0].service == "tts"
    assert result.credits[0].available == 50000

    client.close()