"""(C) Sa nu iesim din folderul proiectului (nici prin symlink)."""


class SandboxError(Exception):
    pass


class Sandbox:
    def __init__(self, root):
        ...

    def resolve(self, path):
        ...

    def is_inside(self, path):
        ...

    def ensure_inside(self, path):
        ...
