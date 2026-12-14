"""(A) Istoricul conversatiei intre cereri."""


class Session:
    def __init__(self, system_prompt=None):
        ...

    def add_user_message(self, content):
        ...

    def add_assistant_message(self, content, tool_calls=None):
        ...

    def add_tool_result(self, tool_call_id, content):
        ...

    def get_messages(self):
        ...

    def rollback_last_turn(self):
        """Cand cererea e oprita cu Ctrl+C."""
        ...

    def clear(self):
        ...
