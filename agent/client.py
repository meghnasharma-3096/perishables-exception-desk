"""Real model client and .env loading. Needs `pip install anthropic` and ANTHROPIC_API_KEY in a local .env."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(path=ROOT / ".env"):
    """Read KEY=value lines into the environment. Never prints values. Existing variables are kept."""
    path = Path(path)
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


class AnthropicClient:
    def __init__(self, max_tokens=1000):
        load_env()
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("ANTHROPIC_API_KEY is missing. Copy .env.example to .env and add your key there.")
        import anthropic  # imported here so tests need no package
        self._client = anthropic.Anthropic()
        self._max_tokens = max_tokens

    def complete(self, system, user, model):
        response = self._client.messages.create(model=model, max_tokens=self._max_tokens, system=system,
                                                messages=[{"role": "user", "content": user}])
        text = "".join(block.text for block in response.content if getattr(block, "type", "") == "text")
        return {"text": text, "input_tokens": response.usage.input_tokens, "output_tokens": response.usage.output_tokens}
