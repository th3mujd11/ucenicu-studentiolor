"""(B) Bucla principala: model -> unelte -> model."""


class CallLimitExceeded(Exception):
    pass


class Agent:
    def __init__(self, llm, tools, session, display, summary, max_calls=20):
        ...

    def handle_request(self, user_input):
        ...

    def _step(self):
        ...

    def _dispatch_tool_call(self, tool_call):
        ...

    def _check_call_limit(self):
        ...
