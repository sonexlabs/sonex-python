import httpx
import pytest

from sonex import Sonex
from sonex.client import SonexClient
from sonex.stt import STT


def test_stt_transcribe(monkeypatch, tmp_path):
    client = SonexClient(api_key="test-key")
    stt = STT(client)

    audio_file = tmp_path / "recording.wav"
    audio_file.write_bytes(b"fake-audio-data")

    def mock_request(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/transcribe"

        assert kwargs["headers"] == {
            "Content-Type": "audio/wav",
        }

        assert kwargs["content"] == b"fake-audio-data"

        return httpx.Response(
            200,
            json={
                "text": "Hello Sonex",
                "duration_seconds": 11.06,
                "model": "valmiki",
                "request_id": "test-request-id",
                "seconds_billed": 11.06,
            },
        )

    monkeypatch.setattr(client, "request", mock_request)

    response = stt.transcribe(
        file=str(audio_file),
    )

    assert isinstance(response, httpx.Response)
    assert response.status_code == 200

    result = response.json()

    assert result["text"] == "Hello Sonex"
    assert result["duration_seconds"] == 11.06
    assert result["model"] == "valmiki"
    assert result["request_id"] == "test-request-id"
    assert result["seconds_billed"] == 11.06

    client.close()


def test_stt_transcribe_with_path(monkeypatch, tmp_path):
    client = SonexClient(api_key="test-key")
    stt = STT(client)

    audio_file = tmp_path / "recording.wav"
    audio_file.write_bytes(b"fake-audio-data")

    def mock_request(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/transcribe"
        assert kwargs["content"] == b"fake-audio-data"

        return httpx.Response(
            200,
            json={
                "text": "Hello Sonex",
                "duration_seconds": 1.0,
                "model": "valmiki",
                "request_id": "test-request-id",
                "seconds_billed": 1.0,
            },
        )

    monkeypatch.setattr(client, "request", mock_request)

    response = stt.transcribe(
        file=audio_file,
    )

    assert response.status_code == 200
    assert response.json()["text"] == "Hello Sonex"

    client.close()


def test_stt_file_not_found(monkeypatch, tmp_path):
    client = SonexClient(api_key="test-key")
    stt = STT(client)

    def mock_request(*args, **kwargs):
        pytest.fail("API should not be called for a missing file")

    monkeypatch.setattr(client, "request", mock_request)

    with pytest.raises(FileNotFoundError):
        stt.transcribe(
            file=tmp_path / "nonexistent.wav",
        )

    client.close()


def test_stt_public_interface():
    client = Sonex(api_key="test-key")

    assert isinstance(client.stt, STT)
    assert callable(client.stt.transcribe)

    client.close()