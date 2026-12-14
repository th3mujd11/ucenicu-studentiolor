"""(C) Unelte pe fisiere."""


class PatchError(Exception):
    pass


class FileTools:
    def __init__(self, sandbox, approver, display, summary):
        ...

    def list_files(self, path="."):
        ...

    def read_file(self, path):
        ...

    def apply_patch(self, path, patch):
        ...

    def _make_diff(self, old, new, path):
        ...
