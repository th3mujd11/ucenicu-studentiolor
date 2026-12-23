"""(B + C + D) Descrierile uneltelor trimise modelului."""

TOOL_SCHEMAS = []

# TODO(B) tools.py -- agent.py depends on schemas() + execute().#
# 1. Schema format (OpenAI "function" tool). Example for C's read_file:
#        {
#            "type": "function",
#            "function": {
#                "name": "read_file",
#                "description": "Citeste un fisier din proiect.",
#                "parameters": {
#                    "type": "object",
#                    "properties": {
#                        "path": {"type": "string", "description": "cale relativa"},
#                    },
#                    "required": ["path"],
#                },
#            },
#        }
#
class UnknownToolError(Exception):
    pass

class ToolRegistry:
    def __init__(self):
        self._tools = {}  # name -> (func, schema)

    def register(self, name, func, schema):
        if name in self._tools:
            raise ValueError(f"Unealta {name} e deja inregistrata")
        self._tools[name] = (func, schema)

    def get(self, name):
        try:
            return self._tools[name][0]
        except KeyError:
            raise UnknownToolError(f"Unealta necunoscuta: {name}") from None

    def schemas(self):
        return [schema for _, schema in self._tools.values()]

    def execute(self, name, arguments):
        return self.get(name)(**arguments)
