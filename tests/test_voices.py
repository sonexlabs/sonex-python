import httpx

from sonex.client import SonexClient
from sonex.models import Balance, Voice
from sonex.voices import Voices


def test_voice_model():
    voice = Voice(
        id="v_abc123",
        name="Priya (Hindi)",
        language="Hindi",
        languages=["Hindi"],
        gender="female",
        provider="panini",
        type="platform",
        preview_url=None,
        tags=["Indian", "Natural, Professional"],
        created_at=None,
    )

    assert voice.id == "v_abc123"
    assert voice.name == "Priya (Hindi)"
    assert voice.language == "Hindi"


def test_balance_model():
    balance = Balance(
        wallet={
            "balance": 5,
            "currency": "USD",
        },
        credits=[
            {
                "service": "tts",
                "available": 50000,
                "next_expiry": None,
            }
        ],
    )

    assert balance.wallet.balance == 5
    assert balance.wallet.currency == "USD"
    assert balance.credits[0].available == 50000


def test_list_voices(monkeypatch):
    client = SonexClient(api_key="test-key")
    voices = Voices(client)

    def mock_request(method, url, **kwargs):
        assert method == "GET"
        assert url == "/v1/voices"

        return httpx.Response(
            200,
            json=[
                {
                    "id": "v_abc123",
                    "name": "Priya (Hindi)",
                    "language": "Hindi",
                    "languages": ["Hindi"],
                    "gender": "female",
                    "provider": "panini",
                    "type": "platform",
                    "preview_url": None,
                    "tags": ["Indian"],
                    "created_at": None,
                }
            ],
        )

    monkeypatch.setattr(client, "request", mock_request)

    result = voices.list()

    assert len(result) == 1
    assert isinstance(result[0], Voice)
    assert result[0].id == "v_abc123"

    client.close()


def test_get_voice(monkeypatch):
    client = SonexClient(api_key="test-key")
    voices = Voices(client)

    def mock_request(method, url, **kwargs):
        assert method == "GET"
        assert url == "/v1/voices/v_abc123"

        return httpx.Response(
            200,
            json={
                "id": "v_abc123",
                "name": "Priya (Hindi)",
                "language": "Hindi",
                "languages": ["Hindi"],
                "gender": "female",
                "provider": "panini",
                "type": "platform",
                "preview_url": None,
                "tags": ["Indian"],
                "created_at": None,
            },
        )

    monkeypatch.setattr(client, "request", mock_request)

    result = voices.get("v_abc123")

    assert isinstance(result, Voice)
    assert result.id == "v_abc123"
    assert result.name == "Priya (Hindi)"

    client.close()


def test_delete_voice(monkeypatch):
    client = SonexClient(api_key="test-key")
    voices = Voices(client)

    def mock_request(method, url, **kwargs):
        assert method == "DELETE"
        assert url == "/v1/voices/v_abc123"

        return httpx.Response(
            200,
            json={
                "deleted": "v_abc123",
            },
        )

    monkeypatch.setattr(client, "request", mock_request)

    result = voices.delete("v_abc123")

    assert result == "v_abc123"

    client.close()


def test_clone_voice_with_audio_url(monkeypatch):
    client = SonexClient(api_key="test-key")
    voices = Voices(client)

    def mock_request(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/voices/clone"

        assert kwargs["data"] == {
            "name": "My Custom Voice",
            "audio_url": "https://example.com/reference.wav",
        }

        return httpx.Response(
            200,
            json={
                "id": "v_xyz789",
                "name": "My Custom Voice",
                "language": None,
                "languages": [],
                "gender": None,
                "provider": "custom",
                "type": "custom",
                "preview_url": "https://storage.sonexlabs.com/voice-profiles/v_xyz789/ref_audio.wav",
                "tags": ["custom", "cloned"],
                "created_at": "2026-08-05T18:19:22.468Z",
            },
        )

    monkeypatch.setattr(client, "request", mock_request)

    result = voices.clone(
        name="My Custom Voice",
        audio_url="https://example.com/reference.wav",
    )

    assert isinstance(result, Voice)
    assert result.id == "v_xyz789"
    assert result.type == "custom"

    client.close()


def test_clone_requires_exactly_one_source():
    client = SonexClient(api_key="test-key")
    voices = Voices(client)

    try:
        voices.clone(name="My Voice")
    except ValueError as exc:
        assert "Exactly one" in str(exc)
    else:
        raise AssertionError("Expected ValueError")

    try:
        voices.clone(
            name="My Voice",
            audio_url="https://example.com/a.wav",
            file="voice.wav",
        )
    except ValueError as exc:
        assert "Exactly one" in str(exc)
    else:
        raise AssertionError("Expected ValueError")

    client.close()