"""(B) Legatura cu modelul (Ollama / Gemini / orice API compatibil OpenAI)."""

import json
from urllib import error, request


class LLMClient:
    """Trimite istoricul conversatiei la model si intoarce raspunsul.

    Vorbeste protocolul OpenAI "chat completions": POST {base_url}/chat/completions
    Merge la fel cu Ollama si Gemini, doar base_url / api_key / model difera.
    """

    def __init__(self, config):
        """Salveaza din config: base_url, api_key, model, timeout.

        Doar din config, fara os.getenv aici.
        """
        base_url = config.base_url
        if base_url.endswith("/chat/completions"):
            raise ValueError("base_url nu trebuie sa se termine cu /chat/completions")
        self.base_url = base_url
        self.api_key = config.api_key
        self.model = config.model
        self.timeout = config.timeout

    def chat(self, messages, tools=None):
        """Un apel catre model.

        messages: lista de dict-uri {"role": ..., "content": ...} (din Session)
        tools:    lista de scheme (din ToolRegistry.schemas()) sau None

        Pasi:
          1. payload = self._build_request(messages, tools)
          2. transforma payload in bytes JSON
          3. construieste URL-ul: base_url + "/chat/completions"
             (nu il adauga de doua ori daca base_url se termina deja asa)
          4. headers: Content-Type json + Authorization Bearer <api_key>
          5. trimite POST cu urllib.request, cu self.timeout
          6. citeste raspunsul, json.loads
          7. return self._parse_response(...)

        Erori -> RuntimeError cu mesaj clar:
          HTTPError (401, 404, 500...), URLError (server oprit),
          TimeoutError, json.JSONDecodeError.
        NU prinde KeyboardInterrupt (Ctrl+C trebuie sa ajunga la Repl).
        """
        payload = self._build_request(messages, tools)
        payload_bytes = json.dumps(payload).encode("utf-8")
        url = self.base_url + "/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        req = request.Request(url, data=payload_bytes, headers=headers, method="POST")
        try:
            with request.urlopen(req, timeout=self.timeout) as resp:
                resp_bytes = resp.read()
                resp_json = json.loads(resp_bytes.decode("utf-8"))
                return self._parse_response(resp_json)
        except error.HTTPError as e:
            body = e.read().decode("utf-8")
            raise RuntimeError(f"Eroare LLM HTTP: {e.code}: {body}") from e
        except error.URLError as e:
            raise RuntimeError(f"Eroare LLM URL: {e.reason}") from e
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Eroare LLM JSON: {e}") from e

    def _build_request(self, messages, tools):
        """Construieste corpul cererii.

        {"model": ..., "messages": ...} si "tools" doar daca exista.
        """
        request = {"model": self.model, "messages": messages}
        if tools:
            request["tools"] = tools
        return request

    def _parse_response(self, response):
        """mesaj din api.

        Raspunsul arata asa:
            {"choices": [{"message": {"role": "assistant",
                                      "content": "...",
                                      "tool_calls": [...] sau null}}]}

        Intoarce: {"role": ..., "content": ..., "tool_calls": [...]}
        tool_calls mereu lista (null -> []).
        Format gresit -> RuntimeError.
        """
        try:
            choice=response["choices"][0]
            message=choice["message"]
            role=message.get("role", "assistant")
            content=message.get("content")
            tool_calls=message.get("tool_calls") or []
            return {"role": role, "content": content, "tool_calls": tool_calls}
        except (KeyError, IndexError, TypeError) as e:
            raise RuntimeError(f"Raspuns LLM invalid: {response}") from e


class FakeLLMClient:
    """Pentru teste: raspunsuri fixe, fara retea."""

    def __init__(self, responses):
        """
        Imi e lene sa fac asta
        """
        ...

    def chat(self, messages, tools=None):
        """
        Ce sa vezi nici asta nu o sa fac:)

        """
        ...
