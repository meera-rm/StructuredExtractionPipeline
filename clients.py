class FakeClient:
    """Returns pre-scripted responses, one per call, in order.
    Records every prompt sent, so tests can assert the error text got through."""

    def __init__(self, responses: list[str]):
        self._responses = list(responses)
        self.calls: list[str] = []

    def complete(self, prompt: str) -> str:
        self.calls.append(prompt)
        if not self._responses:
            raise RuntimeError(
                f"FakeClient ran out of scripted responses "
                f"(was called {len(self.calls)} times)"
            )
        return self._responses.pop(0)


class OllamaClient:
    """Local model over HTTP. Needs `ollama serve` running.
    structured=True turns on Ollama's structured-output mode: the JSON
    schema is passed in the `format` field, so the model can only
    return JSON matching that schema."""

    def __init__(self, model: str = "llama3.2:3b", host: str = "http://localhost:11434",
                                structured: bool = False, schema: dict | None = None):
        if structured and schema is None:
            raise ValueError("structured=True needs a schema, e.g. JobPosting.model_json_schema()")
       
        self.model = model
        self.host = host
        self.structured = structured
        self.schema = schema

    def complete(self, prompt: str) -> str:
        import requests

        body = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0},
        }

        if self.structured:
            body["format"] = self.schema

        r = requests.post(
            f"{self.host}/api/generate",
            json = body,
            timeout = 180,
        )
        r.raise_for_status()
        return r.json()["response"]


class CountingClient:
    def __init__(self, inner): self.inner, self.calls = inner, 0
    def complete(self, prompt): self.calls += 1; return self.inner.complete(prompt)



class AnthropicClient:
    """Hosted model via the Anthropic API. Same complete() interface as the
    other clients, so extract() doesn't change. Needs ANTHROPIC_API_KEY set
    in the environment (locally: .env; when hosted: the platform's env vars)."""

    def __init__(self, model: str = "claude-haiku-4-5", max_tokens: int = 2048):
        import os
        from anthropic import Anthropic  # the installed SDK, not the anthropic/ folder

        key = os.getenv("ANTHROPIC_API_KEY")
        if not key:
            raise ValueError("ANTHROPIC_API_KEY is not set")
        self._client = Anthropic(api_key=key)
        self.model = model
        self.max_tokens = max_tokens

    def complete(self, prompt: str) -> str:
        resp = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=0,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in resp.content if block.type == "text")
