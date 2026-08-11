import httpx

from sonex.client import SonexClient
from sonex.speech import Speech


def test_client_creation():
    client = SonexClient(api_key="test-key")

    assert client.base_url == "https://api.sonexlabs.com"

    client.close()


def test_speech_create(monkeypatch):
    client = SonexClient(api_key="test-key")
    speech = Speech(client)

    def mock_request(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/speech"

        assert kwargs["json"] == {
            "text": "Hello Sonex",
            "language": "auto",
            "speed": 1.0,
            "output_format": "wav",
        }

        return httpx.Response(
            200,
            content=b"fake-audio-data",
        )

    monkeypatch.setattr(client, "request", mock_request)

    audio = speech.create(
        text="Hello Sonex",
    )

    assert audio == b"fake-audio-data"

    client.close()


def test_speech_create_with_voice(monkeypatch):
    client = SonexClient(api_key="test-key")
    speech = Speech(client)

    def mock_request(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/speech"

        assert kwargs["json"] == {
            "text": "Hello Sonex",
            "voice_id": "72ly9crx9v",
            "language": "auto",
            "speed": 1.0,
            "output_format": "wav",
        }

        return httpx.Response(
            200,
            content=b"fake-audio-data",
        )

    monkeypatch.setattr(client, "request", mock_request)

    audio = speech.create(
        text="Hello Sonex",
        voice_id="72ly9crx9v",
    )

    assert audio == b"fake-audio-data"

    client.close()


def test_speech_stream(monkeypatch):
    client = SonexClient(api_key="test-key")
    speech = Speech(client)

    class MockStreamResponse:
        is_success = True

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            pass

        def iter_bytes(self):
            yield b"chunk-1"
            yield b"chunk-2"
            yield b"chunk-3"

    def mock_stream(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/speech/stream"

        assert kwargs["json"] == {
            "text": "Hello Sonex",
            "language": "auto",
            "speed": 1.0,
        }

        assert kwargs["headers"]["Accept"] == "audio/wav"

        return MockStreamResponse()

    monkeypatch.setattr(client, "stream", mock_stream)

    chunks = list(
        speech.stream(
            text="Hello Sonex",
        )
    )

    assert chunks == [
        b"chunk-1",
        b"chunk-2",
        b"chunk-3",
    ]

    client.close()