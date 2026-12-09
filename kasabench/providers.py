"""Model providers. Each turns a prompt into a reply string.

Spec format on the command line: "<provider>:<model>", for example
  anthropic:claude-sonnet-4-5    openai:gpt-4o    openrouter:meta-llama/llama-3.3-70b-instruct
  mock:demo-strong               (offline, for tests and dry runs)
"""
from __future__ import annotations

import asyncio
import hashlib
import os
import random
import re

import httpx


class ProviderError(RuntimeError):
    pass


class Provider:
    name: str

    async def complete(self, prompt: str) -> str:  # pragma: no cover - interface
        raise NotImplementedError

    async def aclose(self) -> None:
        pass


class MockProvider(Provider):
    """Deterministic fake model. Answers correctly with probability `skill`,
    and worse on non-English variants, so the pipeline can be exercised offline."""

    SKILLS = {"demo-strong": 0.9, "demo-weak": 0.5}

    def __init__(self, model: str, items_by_prompt: dict[str, dict] | None = None):
        self.name = f"mock:{model}"
        self.skill = self.SKILLS.get(model, 0.7)
        self.items_by_prompt = items_by_prompt or {}

    async def complete(self, prompt: str) -> str:
        seed = int(hashlib.sha256(f"{self.name}|{prompt}".encode()).hexdigest()[:8], 16)
        rng = random.Random(seed)
        item = self.items_by_prompt.get(prompt)
        if item is None:
            if prompt.startswith("You are grading"):
                return f"Score: {rng.randint(2, 5)}"
            return "I am not sure."
        if item["answer_type"] == "open":
            return "Mock reply for an open question."
        correct = rng.random() < self.skill
        if item["answer_type"] == "numeric":
            value = item["gold"] if correct else item["gold"] + rng.choice([-10, -5, 5, 10])
            return f"Working it out...\nAnswer: {value}"
        letters = sorted(item["options"])
        pick = item["gold"] if correct else rng.choice([x for x in letters if x != item["gold"]])
        return f"Answer: {pick}"


class _HttpProvider(Provider):
    def __init__(self, model: str, max_tokens: int = 1024):
        self.model = model
        self.max_tokens = max_tokens
        self.client = httpx.AsyncClient(timeout=120)

    async def aclose(self) -> None:
        await self.client.aclose()

    async def _post(self, url: str, headers: dict, body: dict) -> dict:
        delay = 2.0
        for attempt in range(5):
            resp = await self.client.post(url, headers=headers, json=body)
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code in (429, 500, 502, 503, 529) and attempt < 4:
                await asyncio.sleep(delay)
                delay *= 2
                continue
            raise ProviderError(f"{self.name}: HTTP {resp.status_code}: {resp.text[:300]}")
        raise ProviderError(f"{self.name}: gave up after retries")


class AnthropicProvider(_HttpProvider):
    def __init__(self, model: str):
        super().__init__(model)
        self.name = f"anthropic:{model}"
        self.key = _need_env("ANTHROPIC_API_KEY")

    async def complete(self, prompt: str) -> str:
        data = await self._post(
            "https://api.anthropic.com/v1/messages",
            {"x-api-key": self.key, "anthropic-version": "2023-06-01"},
            {"model": self.model, "max_tokens": self.max_tokens, "temperature": 0,
             "messages": [{"role": "user", "content": prompt}]},
        )
        return "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")


class OpenAICompatibleProvider(_HttpProvider):
    """OpenAI, OpenRouter, Together, Groq and any other /chat/completions API."""

    BASES = {
        "openai": ("https://api.openai.com/v1", "OPENAI_API_KEY"),
        "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
    }

    def __init__(self, kind: str, model: str):
        super().__init__(model)
        base, env = self.BASES[kind]
        self.name = f"{kind}:{model}"
        self.base = os.environ.get(f"{kind.upper()}_BASE_URL", base)
        self.key = _need_env(env)

    async def complete(self, prompt: str) -> str:
        data = await self._post(
            f"{self.base}/chat/completions",
            {"Authorization": f"Bearer {self.key}"},
            {"model": self.model, "max_tokens": self.max_tokens, "temperature": 0,
             "messages": [{"role": "user", "content": prompt}]},
        )
        return data["choices"][0]["message"]["content"] or ""


def _need_env(var: str) -> str:
    value = os.environ.get(var)
    if not value:
        raise ProviderError(f"Set {var} to use this provider")
    return value


def make_provider(spec: str, items_by_prompt: dict[str, dict] | None = None) -> Provider:
    kind, _, model = spec.partition(":")
    if not model:
        raise ProviderError(f"Model spec '{spec}' should look like provider:model")
    if kind == "mock":
        return MockProvider(model, items_by_prompt)
    if kind == "anthropic":
        return AnthropicProvider(model)
    if kind in OpenAICompatibleProvider.BASES:
        return OpenAICompatibleProvider(kind, model)
    raise ProviderError(f"Unknown provider '{kind}'")


def slug(spec: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", spec)
