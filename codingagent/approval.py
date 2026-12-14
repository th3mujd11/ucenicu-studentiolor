"""(D) Intreaba userul inainte de editari / comenzi."""


class Approver:
    def confirm_patch(self, path, diff):
        ...

    def confirm_command(self, command):
        ...

    def _ask_yes_no(self, question):
        ...


class AutoApprover:
    """Pentru teste."""

    def __init__(self, answer=True):
        ...

    def confirm_patch(self, path, diff):
        ...

    def confirm_command(self, command):
        ...
