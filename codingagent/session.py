import copy


class Session:
    def __init__(self, system_prompt=None):
        self._messages = []
        self._system_prompt = system_prompt

    def __len__(self):
        return len(self._messages)

    def add_user_message(self, content):
        self._messages.append({"content": content, "role": "user"})

    def add_assistant_message(self, content, tool_calls=None):
        d = {"content": content, "role": "assistant"}
        if tool_calls:
            d["tool_calls"] = tool_calls
        self._messages.append(d)

    def add_tool_result(self, tool_call_id, content):
        self._messages.append(
            {"tool_call_id": tool_call_id, "content": content, "role": "tool"}
        )

    def get_messages(self):
        msg = copy.deepcopy(self._messages)
        if self._system_prompt:
            msg.insert(0, {"content": self._system_prompt, "role": "system"})
        return msg

    def rollback_last_turn(self):
        for i in range(len(self._messages) - 1, -1, -1):
            if self._messages[i]["role"] == "user":
                del self._messages[i:]
                return True
        return False

    def clear(self):
        self._messages.clear()
