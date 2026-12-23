"""(B) Teste pentru codingagent/llm.py."""

# TODO(B) tests for llm.py -- file empty now. No network: monkeypatch urlopen.
#
# Helpers:
#     import io, json
#     from types import SimpleNamespace
#     from urllib import error
#     import pytest
#     from codingagent import llm
#     from codingagent.llm import LLMClient, FakeLLMClient
#
#     def make_client(base_url="http://x/v1"):
#         cfg = SimpleNamespace(base_url=base_url, api_key="k", model="m", timeout=5)
#         return LLMClient(cfg)
#
#     class FakeResponse(io.BytesIO):       # works as context manager
#         def __enter__(self): return self
#         def __exit__(self, *a): return False
#
# Tests to write:
# 1. _build_request without tools -> no "tools" key; with tools -> present.
#        p = make_client()._build_request([{"role": "user", "content": "hi"}], None)
#        assert p == {"model": "m", "messages": [...]}
#
# 2. _parse_response valid -> content + tool_calls.
# 3. _parse_response {"choices": []} -> RuntimeError.
# 4. _parse_response with "tool_calls": None -> [] (fails until llm.py TODO 4).
#
# 5. chat() sends right URL / headers / body:
#        captured = {}
#        def fake_urlopen(req, timeout):
#            captured["url"] = req.full_url
#            captured["body"] = json.loads(req.data)
#            captured["auth"] = req.get_header("Authorization")
#            body = {"choices": [{"message": {"content": "ok"}}]}
#            return FakeResponse(json.dumps(body).encode())
#        monkeypatch.setattr(llm.request, "urlopen", fake_urlopen)
#        assert make_client().chat([...])["content"] == "ok"
#        assert captured["url"] == "http://x/v1/chat/completions"
#        assert captured["auth"] == "Bearer k"
#
# 6. base_url already ending in /chat/completions -> not appended twice.
# 7. HTTPError -> RuntimeError containing code + body:
#        def boom(req, timeout):
#            raise error.HTTPError(req.full_url, 401, "no", {}, io.BytesIO(b"bad key"))
# 8. URLError -> RuntimeError "Nu e accesibil".
# 9. TimeoutError -> RuntimeError (fails until llm.py TODO 3).
# 10. KeyboardInterrupt from urlopen propagates (pytest.raises(KeyboardInterrupt)).
# 11. FakeLLMClient: returns in order, raises given exception, raises when empty.
