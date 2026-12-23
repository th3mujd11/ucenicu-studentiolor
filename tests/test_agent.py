"""(B) Teste pentru codingagent/agent.py."""

import pytest

from codingagent.agent import Agent, CallLimitExceeded


class FakeSession:
    def __init__(self):
        self.messages = []

    def add_user_message(self, content):
        self.messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content, tool_calls=None):
        self.messages.append(
            {"role": "assistant", "content": content, "tool_calls": tool_calls or []}
        )

    def add_tool_result(self, tool_call_id, content):
        self.messages.append(
            {"role": "tool", "tool_call_id": tool_call_id, "content": content}
        )

    def get_messages(self):
        return list(self.messages)


class FakeTools:
    def __init__(self):
        self.calls = []

    def schemas(self):
        return [{"type": "function", "function": {"name": "list_files"}}]

    def execute(self, name, arguments):
        self.calls.append((name, arguments))
        if name == "fail":
            raise RuntimeError("unelte defecte")
        return "rezultat unealta"


class FakeDisplay:
    def __init__(self):
        self.assistant = []
        self.tool_calls = []
        self.tool_results = []
        self.summaries = []

    def show_assistant(self, text):
        self.assistant.append(text)

    def show_tool_call(self, name, arguments):
        self.tool_calls.append((name, arguments))

    def show_tool_result(self, name, result):
        self.tool_results.append((name, result))

    def show_summary(self, summary):
        self.summaries.append(summary)


class FakeSummary:
    def __init__(self):
        self.visible = True

    def render(self):
        return "rezumat"


class FakeLLM:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def chat(self, messages, tools=None):
        self.calls.append((messages, tools))
        if not self.responses:
            raise RuntimeError("Nu mai sunt raspunsuri")
        response = self.responses.pop(0)
        if isinstance(response, BaseException):
            raise response
        return response


# TODO(B) more tests for agent.py (helpers above are enough):
#
# 1. Two tool calls in one reply -> 2 tool results, ids match:
#        reply = {"content": None, "tool_calls": [tc("a"), tc("b")]}
#        agent, _, _, session, *_ = make_agent([reply, {"content": "gata"}])
#        agent.handle_request("x")
#        ids = [m["tool_call_id"] for m in session.messages if m["role"] == "tool"]
#        assert ids == ["a", "b"]
#
# 2. Tool call WITHOUT id -> generated id saved in assistant msg == tool result id.
#
# 3. Limit hit mid-batch -> every tool_call still has a result
#    ("Nu s-a rulat ..."), so next request won't 400.
#
# 4. Non-str result: FakeTools.execute returns {"a": 1} -> session gets '{"a": 1}'.
#    (subclass FakeTools or add a name branch in execute)
#
# 5. Arguments not object (e.g. "[1, 2]") -> error text, tool not executed.
#
# 6. Arguments already dict (Ollama style) -> executed with that dict.
#
# 7. Summary shown even when llm raises: llm responses=[RuntimeError("down")],
#    then display.summaries == ["rezumat"].
#
# 8. After agent.py TODO 1 (Option A): RuntimeError -> show_error called,
#    no exception. Add `self.errors` + show_error() to FakeDisplay.
#
# 9. KeyboardInterrupt from llm propagates:
#        with pytest.raises(KeyboardInterrupt): agent.handle_request("x")
#
# Small helper to cut repetition:
#     def tc(id_, name="list_files", args="{}"):
#         return {"id": id_, "type": "function",
#                 "function": {"name": name, "arguments": args}}


def make_agent(responses, max_calls=20):
    llm = FakeLLM(responses)
    tools = FakeTools()
    session = FakeSession()
    display = FakeDisplay()
    summary = FakeSummary()
    agent = Agent(llm, tools, session, display, summary, max_calls=max_calls)
    return agent, llm, tools, session, display, summary


def test_text_response_finishes_request():
    agent, llm, tools, session, display, summary = make_agent(
        [{"role": "assistant", "content": "Gata", "tool_calls": []}]
    )

    result = agent.handle_request("Salut")

    assert result == "Gata"
    assert session.messages[0] == {"role": "user", "content": "Salut"}
    assert display.assistant == ["Gata"]
    assert display.summaries == ["rezumat"]
    assert len(llm.calls) == 1
    assert tools.calls == []


def test_tool_call_runs_and_model_is_called_again():
    agent, llm, tools, session, display, summary = make_agent(
        [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call-1",
                        "function": {"name": "list_files", "arguments": {"path": "."}},
                    }
                ],
            },
            {"role": "assistant", "content": "Am listat fisierele", "tool_calls": []},
        ]
    )

    result = agent.handle_request("Listeaza fisierele")

    assert result == "Am listat fisierele"
    assert tools.calls == [("list_files", {"path": "."})]
    assert display.tool_calls == [("list_files", {"path": "."})]
    assert display.tool_results == [("list_files", "rezultat unealta")]
    assert any(message["role"] == "tool" for message in session.messages)
    assert len(llm.calls) == 2


def test_invalid_json_returns_error_without_executing_tool():
    agent, llm, tools, session, display, summary = make_agent(
        [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call-2",
                        "function": {"name": "list_files", "arguments": "{"},
                    }
                ],
            },
            {"role": "assistant", "content": "Am finisat", "tool_calls": []},
        ]
    )

    result = agent.handle_request("Incearca")

    assert result == "Am finisat"
    assert tools.calls == []
    assert display.tool_results
    assert "Argumente JSON invalide" in display.tool_results[0][1]


def test_tool_exception_is_sent_back_to_session():
    agent, llm, tools, session, display, summary = make_agent(
        [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call-3",
                        "function": {"name": "fail", "arguments": {}},
                    }
                ],
            },
            {"role": "assistant", "content": "Am vazut eroarea", "tool_calls": []},
        ]
    )

    result = agent.handle_request("Ruleaza")

    assert result == "Am vazut eroarea"
    tool_messages = [
        message for message in session.messages if message["role"] == "tool"
    ]
    assert tool_messages
    assert "Eroare la rularea uneltei" in tool_messages[0]["content"]


def test_call_limit_is_enforced():
    agent, llm, tools, session, display, summary = make_agent(
        [{"role": "assistant", "content": None, "tool_calls": []}],
        max_calls=0,
    )

    with pytest.raises(CallLimitExceeded):
        agent.handle_request("Nu putea")

    assert display.summaries == ["rezumat"]
