"""(D) Rularea comenzilor cu timeout."""


class CommandResult:
    """stdout, stderr, exit_code, timed_out"""

    def __init__(self, stdout, stderr, exit_code, timed_out=False):
        ...


class CommandRunner:
    def __init__(self, sandbox, approver, display, summary, timeout=30):
        ...

    def run(self, command):
        ...
