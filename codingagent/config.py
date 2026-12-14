"""(B) Citeste .env si setarile."""


class Config:
    @classmethod
    def from_env(cls, env_file=".env"):
        ...
