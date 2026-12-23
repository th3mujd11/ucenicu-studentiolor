"""(B) Citeste .env si setarile"""

import os

from dotenv import load_dotenv

DEFAULTS = {
    "ollama": {"base_url": "http://localhost:11434/v1", "model": "qwen2.5-coder"},
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.5-flash",
    },
}


class Config:
    @classmethod
    def from_env(cls, env_file=".env"):
        """citeste variabilele de mediu si returneaza un obiect config"""
        load_dotenv(env_file)
        provider = os.getenv("PROVIDER", "ollama").lower()

        if provider == "ollama":
            base_url = os.getenv("OLLAMA_BASE_URL", DEFAULTS["ollama"]["base_url"])
            api_key = os.getenv("OLLAMA_API_KEY", "ollama")
            model = os.getenv("MODEL", DEFAULTS["ollama"]["model"])
        elif provider == "gemini":
            base_url = os.getenv("GEMINI_BASE_URL", DEFAULTS["gemini"]["base_url"])
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("provider=gemini dar GEMINI_API_KEY lipseste din .env")
            model = os.getenv("GEMINI_MODEL", DEFAULTS["gemini"]["model"])
        else:
            raise ValueError(f"provider necunoscut: {provider!r} (ollama sau gemini)")

        return cls(
            provider=provider,
            base_url=base_url,
            api_key=api_key,
            model=model,
            max_calls=int(os.getenv("MAX_CALLS", "20")),
            timeout=float(os.getenv("LLM_TIMEOUT", "120")),
        )

    def __init__(self, provider, base_url, api_key, model, max_calls=20, timeout=120):
        self.provider = provider
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.max_calls = max_calls
        self.timeout = timeout
