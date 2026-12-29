import httpx

from sonex import Sonex
from sonex.chat import Chat
from sonex.client import SonexClient


def test_chat_create(monkeypatch):
    client = SonexClient(api_key="test-key")
    chat = Chat(client)

    def mock_request(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/chat/completions"

        assert kwargs["json"] == {
            "model": "vyas",
            "messages": [
                {
                    "role": "user",
                    "content": "Name three Indian rivers in one line.",
                }
            ],
            "max_tokens": 60,
        }

        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "Ganga, Yamuna, Brahmaputra.",
                        }
                    }
                ]
            },
        )

    monkeypatch.setattr(client, "request", mock_request)

    response = chat.completions.create(
        model="vyas",
        messages=[
            {
                "role": "user",
                "content": "Name three Indian rivers in one line.",
            }
        ],
        max_tokens=60,
    )

    assert response.status_code == 200
    assert (
        response.json()["choices"][0]["message"]["content"]
        == "Ganga, Yamuna, Brahmaputra."
    )

    client.close()


def test_chat_create_default_model(monkeypatch):
    client = SonexClient(api_key="test-key")
    chat = Chat(client)

    def mock_request(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/chat/completions"

        assert kwargs["json"] == {
            "model": "vyas",
            "messages": [
                {
                    "role": "user",
                    "content": "Hello",
                }
            ],
            "max_tokens": 60,
        }

        return httpx.Response(
            200,
            json={"message": "Hello"},
        )

    monkeypatch.setattr(client, "request", mock_request)

    response = chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Hello",
            }
        ],
        max_tokens=60,
    )

    assert response.status_code == 200

    client.close()


def test_chat_create_without_max_tokens(monkeypatch):
    client = SonexClient(api_key="test-key")
    chat = Chat(client)

    def mock_request(method, url, **kwargs):
        assert method == "POST"
        assert url == "/v1/chat/completions"

        assert kwargs["json"] == {
            "model": "vyas",
            "messages": [
                {
                    "role": "user",
                    "content": "Hello",
                }
            ],
        }

        return httpx.Response(
            200,
            json={"message": "Hello"},
        )

    monkeypatch.setattr(client, "request", mock_request)

    response = chat.completions.create(
        model="vyas",
        messages=[
            {
                "role": "user",
                "content": "Hello",
            }
        ],
    )

    assert response.status_code == 200

    client.close()


def test_chat_public_interface():
    client = Sonex(api_key="test-key")

    assert isinstance(client.chat, Chat)
    assert callable(client.chat.completions.create)

    client.close()