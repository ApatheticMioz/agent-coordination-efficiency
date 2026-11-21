"""LLM backends: OpenAI-compatible client (OpenAI, vLLM, SGLang, Ollama, OpenRouter, Gemini
OpenAI-compat, Together, ...), a persistent response cache, and an offline mock for smoke tests.

The backend never makes budget decisions. It returns raw text + provider usage; ``agents.agent``
counts tokens with the canonical tokenizer and enforces the ledger.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import sqlite3
import threading
import time
from dataclasses import asdict, dataclass

# USD per 1M tokens (input, output). Matched by model-name prefix (longest prefix wins).
# Override per run with --price-in/--price-out. Unknown / local models cost 0.
PRICES = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4.1-nano": (0.10, 0.40),
    "gpt-4.1": (2.00, 8.00),
    "gemini-2.0-flash": (0.10, 0.40),
    "gemini-2.5-flash": (0.30, 2.50),
    "mock": (0.0, 0.0),
}

THINK_RE = re.compile(r"<think>.*?(?:</think>|\Z)", re.S | re.I)


def price_for(model: str) -> tuple[float, float]:
    m = model.split("/")[-1].lower()
    best = ""
    for k in PRICES:
        if m.startswith(k) and len(k) > len(best):
            best = k
    return PRICES.get(best, (0.0, 0.0))


def cost_usd(model: str, pt: int, ct: int, price: tuple[float, float] | None = None) -> float:
    pi, po = price or price_for(model)
    return pt * pi / 1e6 + ct * po / 1e6


@dataclass
class Sample:
    text: str
    finish: str
    hidden_reasoning: int = 0  # provider-reported hidden "thinking" tokens attributed to this sample


@dataclass
class ChatResult:
    samples: list[Sample]
    prompt_tokens: int
    completion_tokens: int
    latency: float
    cached: bool = False

    def to_json(self) -> str:
        return json.dumps({"samples": [asdict(s) for s in self.samples], "prompt_tokens": self.prompt_tokens,
                           "completion_tokens": self.completion_tokens, "latency": self.latency})

    @classmethod
    def from_json(cls, s: str) -> "ChatResult":
        d = json.loads(s)
        return cls([Sample(**x) for x in d["samples"]], d["prompt_tokens"], d["completion_tokens"],
                   d["latency"], cached=True)


# --------------------------------------------------------------------------- cache
class ResponseCache:
    """SQLite cache keyed by the full request. Makes crashed/errored jobs resumable without re-paying
    for completed calls, and makes reruns bit-identical. Thread-safe (single connection + lock)."""

    def __init__(self, path: str):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self._db = sqlite3.connect(path, check_same_thread=False, timeout=60)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("CREATE TABLE IF NOT EXISTS r (k TEXT PRIMARY KEY, v TEXT NOT NULL, ts REAL)")
        self._db.commit()
        self._lock = threading.Lock()

    def get(self, key: str):
        with self._lock:
            row = self._db.execute("SELECT v FROM r WHERE k=?", (key,)).fetchone()
        return ChatResult.from_json(row[0]) if row else None

    def put(self, key: str, res: ChatResult):
        with self._lock:
            self._db.execute("INSERT OR REPLACE INTO r VALUES (?,?,?)", (key, res.to_json(), time.time()))
            self._db.commit()


def request_key(**kw) -> str:
    return hashlib.sha256(json.dumps(kw, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# --------------------------------------------------------------------------- pacing
class RateLimiter:
    """Thread-safe interval pacer (requests per minute)."""

    def __init__(self, rpm: float = 0.0):
        self.min_interval = (60.0 / rpm) if rpm and rpm > 0 else 0.0
        self._lock = threading.Lock()
        self._next = 0.0

    def wait(self):
        if self.min_interval <= 0:
            return
        with self._lock:
            now = time.monotonic()
            start = max(now, self._next)
            self._next = start + self.min_interval
        if start > now:
            time.sleep(start - now)


# --------------------------------------------------------------------------- base
class BaseLLM:
    model: str = "base"
    provider: str = "base"
    base_url: str = ""

    def __init__(self, cache: ResponseCache | None = None):
        self.cache = cache

    def describe(self) -> dict:
        return {"model": self.model, "provider": self.provider, "base_url": self.base_url}

    def chat(self, messages, max_tokens, temperature, n=1, seed=None, json_mode=False, occurrence=0) -> ChatResult:
        key = None
        if self.cache is not None:
            key = request_key(model=self.model, provider=self.provider, base_url=self.base_url, messages=messages,
                              max_tokens=int(max_tokens), temperature=float(temperature), n=int(n), seed=seed,
                              json_mode=bool(json_mode), occurrence=int(occurrence))
            hit = self.cache.get(key)
            if hit is not None and len(hit.samples) == n:
                return hit
        res = self._chat(messages, int(max_tokens), float(temperature), int(n), seed, bool(json_mode))
        if self.cache is not None and key is not None:
            self.cache.put(key, res)
        return res

    def _chat(self, messages, max_tokens, temperature, n, seed, json_mode) -> ChatResult:  # pragma: no cover
        raise NotImplementedError

    def embed(self, texts: list[str]) -> list[list[float]]:  # pragma: no cover
        raise NotImplementedError


# --------------------------------------------------------------------------- OpenAI-compatible
class OpenAICompatLLM(BaseLLM):
    TRANSIENT = ("RateLimitError", "APITimeoutError", "APIConnectionError", "InternalServerError",
                 "ServiceUnavailableError", "Timeout", "ConnectionError")

    def __init__(self, model: str, base_url: str | None = None, api_key: str | None = None, rpm: float = 0.0,
                 num_ctx: int = 16384, disable_thinking: bool = True, cache: ResponseCache | None = None,
                 max_attempts: int = 8, timeout: float = 360.0, embed_model: str | None = None,
                 embed_base_url: str | None = None, embed_api_key: str | None = None):
        super().__init__(cache)
        from openai import OpenAI

        self.model = model
        self.base_url = str(base_url or os.getenv("OPENAI_BASE_URL") or "")
        u = self.base_url.lower()
        if "generativelanguage.googleapis.com" in u:
            self.provider = "gemini"
        elif "openrouter.ai" in u:
            self.provider = "openrouter"
        elif ":11434" in u or "ollama" in u or (api_key or "").lower() == "ollama":
            self.provider = "ollama"
        elif u and "api.openai.com" not in u:
            self.provider = "openai-compatible"  # vLLM / SGLang / Together / LM Studio ...
        else:
            self.provider = "openai"
        self.supports_n = self.provider in ("openai", "openai-compatible")
        self.disable_thinking = disable_thinking
        self.num_ctx = num_ctx
        self.max_attempts = max_attempts
        if not rpm:
            env = os.getenv("RATE_LIMIT_RPM", "")
            if env:
                rpm = float(env)
            elif self.provider == "gemini":
                rpm = 12.0
            elif self.provider == "openrouter" and ":free" in model:
                rpm = 16.0
        self.rpm = rpm
        self._pacer = RateLimiter(rpm)
        key = api_key or os.getenv("OPENAI_API_KEY") or ("ollama" if self.provider == "ollama" else "EMPTY")
        self.client = OpenAI(base_url=base_url or os.getenv("OPENAI_BASE_URL") or None, api_key=key,
                             max_retries=0, timeout=timeout)
        self.embed_model = embed_model or os.getenv("EMBED_MODEL") or (
            "nomic-embed-text" if self.provider == "ollama" else "text-embedding-3-small")
        self._embed_client = self.client
        if embed_base_url or embed_api_key:
            self._embed_client = OpenAI(base_url=embed_base_url or None, api_key=embed_api_key or key,
                                        max_retries=0, timeout=timeout)
        mlow = model.lower().split("/")[-1]
        self._reasoning_model = bool(re.match(r"^(o1|o3|o4|gpt-5)", mlow))

    def describe(self) -> dict:
        d = super().describe()
        d.update(rpm=self.rpm, supports_n=self.supports_n, disable_thinking=self.disable_thinking,
                 reasoning_model=self._reasoning_model)
        return d

    # ---------------------------------------------------------------- retry
    def _retry(self, fn, **kw):
        delay = 2.0
        repeat_attempts = 0
        timeout_attempts = 0
        kw = dict(kw)
        for attempt in range(self.max_attempts):
            self._pacer.wait()
            try:
                return fn(**kw)
            except Exception as e:  # noqa: BLE001
                name, msg = type(e).__name__, str(e)
                status = getattr(e, "status_code", None)
                if "repeat limit" in msg.lower():
                    if attempt == self.max_attempts - 1:
                        raise
                    if "response_format" in kw:
                        kw.pop("response_format", None)
                        continue
                    repeat_attempts += 1
                    if repeat_attempts > 3:
                        raise
                    if kw.get("seed") is not None:
                        kw["seed"] = (int(kw["seed"]) + attempt + 1) % (2 ** 31)
                    continue
                if name in ("APITimeoutError", "Timeout") or "timed out" in msg.lower():
                    timeout_attempts += 1
                    if timeout_attempts > 2 or attempt == self.max_attempts - 1:
                        raise
                    if kw.get("seed") is not None:
                        kw["seed"] = (int(kw["seed"]) + attempt + 1) % (2 ** 31)
                    time.sleep(0.5)
                    continue
                transient = (name in self.TRANSIENT or status in (408, 409, 425, 429, 500, 502, 503, 504)
                             or "429" in msg or "RESOURCE_EXHAUSTED" in msg or "overloaded" in msg.lower())
                if not transient or attempt == self.max_attempts - 1:
                    raise
                time.sleep(delay * (0.75 + 0.5 * random.random()))
                delay = min(delay * 2.0, 90.0)

    def _kwargs(self, messages, max_tokens, temperature, seed, json_mode):
        kw = dict(model=self.model, messages=messages)
        if self._reasoning_model:
            kw["max_completion_tokens"] = max_tokens  # o-series / gpt-5: no temperature, hidden reasoning
        else:
            kw["max_tokens"] = max_tokens
            kw["temperature"] = temperature
        if json_mode:
            kw["response_format"] = {"type": "json_object"}
        if seed is not None and self.provider != "gemini":
            kw["seed"] = int(seed) % (2 ** 31)
        extra = {}
        if self.provider == "ollama":
            extra["options"] = {"num_ctx": int(self.num_ctx)}
            if self.disable_thinking:
                extra["think"] = False
        elif self.provider == "openrouter":
            if self.disable_thinking:
                extra["reasoning"] = {"enabled": False}
        elif self.provider == "openai-compatible" and self.disable_thinking:
            extra["chat_template_kwargs"] = {"enable_thinking": False}  # Qwen3 / vLLM / SGLang
        if extra:
            kw["extra_body"] = extra
        return kw

    @staticmethod
    def _hidden(usage) -> int:
        try:
            d = getattr(usage, "completion_tokens_details", None)
            return int(getattr(d, "reasoning_tokens", 0) or 0) if d else 0
        except Exception:
            return 0

    def _one(self, kw, n):
        try:
            return self._retry(self.client.chat.completions.create, **kw, n=n)
        except Exception as e:  # graceful degradation for servers without json mode / thinking toggles
            msg = str(e).lower()
            if "response_format" in kw and ("response_format" in msg or "json" in msg):
                kw = {k: v for k, v in kw.items() if k != "response_format"}
                return self._retry(self.client.chat.completions.create, **kw, n=n)
            if "extra_body" in kw and ("chat_template_kwargs" in msg or "think" in msg or "reasoning" in msg
                                       or "extra" in msg):
                kw = {k: v for k, v in kw.items() if k != "extra_body"}
                return self._retry(self.client.chat.completions.create, **kw, n=n)
            raise

    def _chat(self, messages, max_tokens, temperature, n, seed, json_mode) -> ChatResult:
        kw = self._kwargs(messages, max_tokens, temperature, seed, json_mode)
        t0 = time.perf_counter()
        samples: list[Sample] = []
        pt = ct = 0
        if n > 1 and self.supports_n:
            try:
                r = self._one(dict(kw), n)
                hid = self._hidden(r.usage)
                ch = list(r.choices)
                for c in ch:
                    samples.append(self._sample(c, hid // max(1, len(ch))))
                pt += r.usage.prompt_tokens if r.usage else 0
                ct += r.usage.completion_tokens if r.usage else 0
            except Exception:
                samples = []
        k = 0
        while len(samples) < n:
            k2 = dict(kw)
            if seed is not None and "seed" in k2:
                k2["seed"] = (int(seed) + k) % (2 ** 31)
            r = self._one(k2, 1)
            samples.append(self._sample(r.choices[0], self._hidden(r.usage)))
            # n=1 loop: the provider re-bills the prompt each time; cost reflects that
            pt += r.usage.prompt_tokens if r.usage else 0
            ct += r.usage.completion_tokens if r.usage else 0
            k += 1
        return ChatResult(samples[:n], pt, ct, time.perf_counter() - t0)

    @staticmethod
    def _sample(choice, hidden: int) -> Sample:
        msg = choice.message
        text = msg.content or ""
        think = THINK_RE.findall(text)
        if think:  # inline <think> blocks (Qwen3/DeepSeek-R1 style) are hidden reasoning, not output
            text = THINK_RE.sub("", text).strip()
            from .tokens import count_tokens

            hidden += sum(count_tokens(t) for t in think)
        return Sample(text=text, finish=str(choice.finish_reason or ""), hidden_reasoning=int(hidden))

    def embed(self, texts):
        r = self._retry(self._embed_client.embeddings.create, model=self.embed_model, input=texts)
        return [d.embedding for d in r.data]


# --------------------------------------------------------------------------- mock (offline)
class MockLLM(BaseLLM):
    """Deterministic offline backend that emits *format-correct* responses for every role in the
    harness. It exists to smoke-test the full pipeline (budgets, parsing, analysis) for free.
    Answers are random; results from the mock are meaningless as science.

    ``accuracy`` sets P(answer == gold) when a gold label is recoverable from the prompt (never in
    real tasks), otherwise answers are random. ``overrun`` makes outputs occasionally exceed
    max_tokens so the hard-truncation path is exercised.
    """

    provider = "mock"

    def __init__(self, model: str = "mock", cache: ResponseCache | None = None, overrun: float = 0.15,
                 verbosity: float = 0.8):
        super().__init__(cache)
        self.model = model
        self.overrun = overrun
        self.verbosity = verbosity

    def _rng(self, messages, seed, i):
        h = hashlib.sha256((json.dumps(messages) + f"|{seed}|{i}").encode()).hexdigest()
        return random.Random(int(h[:16], 16))

    @staticmethod
    def _answer(prompt: str, rng: random.Random) -> str:
        if '"correctness"' in prompt:
            return json.dumps({d: rng.choice(["PASS", "FAIL"]) for d in
                               ["correctness", "security", "efficiency", "documentation"]})
        m = re.search(r"Answer all (\d+) parts", prompt) or re.search(r"There are (\d+) parts", prompt)
        if "SUPPORTS" in prompt and m:
            k = int(m.group(1))
            return json.dumps([rng.choice(["SUPPORTS", "REFUTES", "NOT ENOUGH INFO"]) for _ in range(k)])
        if "number only" in prompt:
            return str(rng.randint(0, 120))
        return rng.choice(["Paris", "1990", "John Smith", "yes", "no"])

    def _gen(self, messages, max_tokens, rng) -> str:
        sys_ = messages[0]["content"] if messages and messages[0]["role"] == "system" else ""
        prompt = "\n".join(m["content"] for m in messages)
        last = messages[-1]["content"]
        filler_n = max(0, int(max_tokens * self.verbosity * rng.uniform(0.3, 1.0)))
        if rng.random() < self.overrun:
            filler_n = int(max_tokens * 1.3)
        filler = " ".join(rng.choice(["step", "so", "thus", "check", "value", "the", "claim", "code"])
                          for _ in range(filler_n))
        ans = self._answer(prompt, rng)
        if "COORDINATOR" in sys_:
            pm = re.search(r"has (\d+) numbered parts", sys_)
            if pm:
                k = int(pm.group(1))
                ws = [{"parts": [i + 1], "focus": "verify this part"} for i in range(k)]
            else:
                ws = [{"parts": [], "focus": f"subgoal {i + 1}"} for i in range(2)]
            return json.dumps({"workers": ws})
        if "DECOMPOSER" in sys_:
            return "1. Read the task.\n2. Work it out.\n3. Check.\n" + filler[: 200]
        if "Output ONLY one line" in sys_:
            return f"FINAL ANSWER: {ans}"
        if "PART k" in sys_ or "PART k" in last:
            parts = re.findall(r"Part\(s\) \[([\d, ]+)\]", last)
            ids = [int(x) for x in parts[0].split(",")] if parts else [1]
            verd = [rng.choice(["SUPPORTS", "REFUTES", "NOT ENOUGH INFO"]) if "SUPPORTS" in prompt
                    else rng.choice(["PASS", "FAIL"]) for _ in ids]
            body = "\n".join(f"PART {i}: {v}" for i, v in zip(ids, verd))
            return f"<work>{filler}</work>\n<handoff>{body}</handoff>"
        if "<handoff>" in sys_ or "<handoff>" in last:
            return f"<work>{filler}</work>\n<handoff>Result summary. FINAL ANSWER: {ans}</handoff>"
        return f"{filler}\nFINAL ANSWER: {ans}"

    def _chat(self, messages, max_tokens, temperature, n, seed, json_mode) -> ChatResult:
        from .tokens import count_tokens

        samples = []
        for i in range(n):
            rng = self._rng(messages, seed, i)
            text = self._gen(messages, max_tokens, rng)
            samples.append(Sample(text=text, finish="stop"))
        pt = sum(count_tokens(m["content"]) for m in messages)
        ct = sum(count_tokens(s.text) for s in samples)
        return ChatResult(samples, pt, ct, 0.001 * n)

    def embed(self, texts):
        out = []
        for t in texts:
            rng = random.Random(int(hashlib.sha256(t.encode()).hexdigest()[:12], 16))
            out.append([rng.gauss(0, 1) for _ in range(32)])
        return out


def build_llm(model: str, *, base_url=None, api_key=None, rpm=0.0, num_ctx=16384, disable_thinking=True,
              cache_path: str | None = None, embed_model=None, embed_base_url=None, embed_api_key=None) -> BaseLLM:
    cache = ResponseCache(cache_path) if cache_path else None
    if model == "mock" or model.startswith("mock:"):
        return MockLLM(model=model, cache=cache)
    return OpenAICompatLLM(model, base_url=base_url, api_key=api_key, rpm=rpm, num_ctx=num_ctx,
                           disable_thinking=disable_thinking, cache=cache, embed_model=embed_model,
                           embed_base_url=embed_base_url, embed_api_key=embed_api_key)


__all__ = ["BaseLLM", "OpenAICompatLLM", "MockLLM", "ResponseCache", "ChatResult", "Sample", "build_llm",
           "cost_usd", "price_for", "PRICES"]
