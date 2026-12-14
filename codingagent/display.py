"""(D) Afisarea in terminal."""


class Display:
    def show_assistant(self, text):
        ...

    def show_tool_call(self, name, arguments):
        ...

    def show_tool_result(self, name, result):
        ...

    def show_diff(self, diff):
        ...

    def show_command(self, command):
        ...

    def show_error(self, message):
        ...

    def show_summary(self, summary):
        ...
