"""(D) Rezumatul de la final: ce s-a modificat, ce comenzi au rulat."""


class RunSummary:
    def __init__(self):
        ...

    def record_edit(self, path):
        ...

    def record_command(self, command, exit_code):
        ...

    def render(self):
        ...
