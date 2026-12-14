"""(B) Legatura cu modelul (Ollama / API, compatibil OpenAI)."""


class LLMClient:
    def __init__(self, config):
        ...

    def chat(self, messages, tools=None):
        ...

    def _build_request(self, messages, tools):
        ...

    def _parse_response(self, response):
        ...


class FakeLLMClient:
    """Pentru teste, raspunsuri fixe."""

    def __init__(self, responses):
        ...

    def chat(self, messages, tools=None):
        ...
