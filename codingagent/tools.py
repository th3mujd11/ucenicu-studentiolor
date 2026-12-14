"""(B + C + D) Descrierile uneltelor trimise modelului."""

TOOL_SCHEMAS = []


class ToolRegistry:
    def __init__(self):
        ...

    def register(self, name, func, schema):
        ...

    def get(self, name):
        ...

    def schemas(self):
        ...

    def execute(self, name, arguments):
        ...
