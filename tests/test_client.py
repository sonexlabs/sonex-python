from sonex import Sonex


def test_sonex_public_interface():
    client = Sonex(api_key="test-key")

    assert client.speech is not None
    assert client.voices is not None
    assert client.billing is not None

    client.close()