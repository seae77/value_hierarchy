"""A failed or empty model answer raises; it is never an empty text."""

from types import SimpleNamespace

import pytest

from generator.openai_client import ModelCallError, OpenAIClient


def client_answering(answer):
    def create(**_):
        if isinstance(answer, Exception):
            raise answer
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=answer))])

    client = OpenAIClient(api_key="test-key")
    client.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return client


@pytest.mark.parametrize("answer", [RuntimeError("quota used up"), None, "  "])
def test_a_call_without_a_text_raises(answer):
    client = client_answering(answer)
    for call in (client.generate_scenario, client.generate_vignette, client.generate_question):
        with pytest.raises(ModelCallError):
            call("prompt")
    with pytest.raises(ModelCallError):
        client.review("system", "prompt")


def test_a_text_is_returned_trimmed():
    assert client_answering(" text ").generate_scenario("prompt") == "text"
