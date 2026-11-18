"""Core: token counting, isomorphic budget ledger, real LLM client."""
from __future__ import annotations
import os, time, threading
from dataclasses import dataclass
from openai import OpenAI

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    import tiktoken
    _ENC = tiktoken.get_encoding("o200k_base")
except Exception:  # offline / unknown encoding -> rough fallback
    _ENC = None

# USD per 1M tokens (input, output). Local models (qwen, llama) cost 0; unknown models cost 0.
PRICES = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
    "gemini": (0.10, 0.40),
    "qwen": (0.0, 0.0),
    "llama": (0.0, 0.0),
}


def count_tokens(text: str) -> int:
    if not text:
        return 0
    return len(_ENC.encode(text)) if _ENC else max(1, len(text) // 4)


def truncate_tokens(text: str, n: int) -> str:
    if n <= 0:
        return ""
    if _ENC is None:
        return text[: n * 4]
    ids = _ENC.encode(text)
    return text if len(ids) <= n else _ENC.decode(ids[:n])


@dataclass
class Cfg:
    temperature: float = 0.2        # proposal: tau = 0.2
    temp_diverse: float = 0.7       # BoN / debate round-0 need sample diversity
    bon_max_n: int = 5
    bon_sample_tokens: int = 350    # target tokens per Best-of-N sample
    reflect_rounds: int = 3
    max_workers: int = 5            # hierarchical: max parallel sub-agents
    debate_agents: int = 3
    debate_rounds: int = 2
    drift: bool = False             # compute embedding semantic drift per handoff
    embed_model: str = os.getenv("EMBED_MODEL", "text-embedding-3-small")


class Ledger:
    """Isomorphic token ledger.  Budget_total = T_input+T_reasoning+T_coord+T_output <= B.

    Marginal-token rule (identical for every topology):
      * generated tokens are charged once (reasoning | coord | output)
      * tokens an agent newly ingests are charged once: first read of the task and
        a single agent's own system prompt -> input; everything another agent
        sends/assigns (system role prompts of MAS agents, re-read task copies,
        handoffs, critiques) -> coord
      * an agent re-reading its OWN prior context (KV-cache) is free.
    B_terminal tokens are reserved for the forced final answer; deliberation
    (input+reasoning+coord) is hard-capped at B - B_terminal.
    Raw API-billed tokens are logged separately for cost.
    """
    def __init__(self, B: int, B_terminal: int = 256):
        self.B = B
        self.B_terminal = min(B_terminal, B // 2)
        self.B_delib = B - self.B_terminal
        self.t = dict(input=0, reasoning=0, coord=0, output=0)
        self.api_prompt = self.api_completion = self.calls = 0
        self.latency = 0.0
        self._lock = threading.Lock()

    def delib_used(self): return self.t["input"] + self.t["reasoning"] + self.t["coord"]
    def remaining(self): return max(0, self.B_delib - self.delib_used())
    def total(self): return sum(self.t.values())
    def cor(self): return self.t["coord"] / self.total() if self.total() else 0.0

    def charge(self, kind: str, n: int):
        with self._lock:
            self.t[kind] += int(n)

    def record_api(self, pt, ct, lat):
        with self._lock:
            self.api_prompt += pt; self.api_completion += ct
            self.calls += 1; self.latency += lat


@dataclass
class Reply:
    text: str
    finish: str
    tokens: int


class _RateLimiter:
    """Thread-safe interval pacer to prevent 429 RateLimitError on capped free-tier APIs."""
    def __init__(self, rpm: float = 0.0):
        self.min_interval = (60.0 / rpm) if rpm and rpm > 0 else 0.0
        self._lock = threading.Lock()
        self._next_ts = 0.0

    def wait(self):
        if self.min_interval <= 0:
            return
        with self._lock:
            now = time.monotonic()
            if now < self._next_ts:
                delay = self._next_ts - now
                self._next_ts += self.min_interval
            else:
                delay = 0.0
                self._next_ts = now + self.min_interval
        if delay > 0:
            time.sleep(delay)


class LLM:
    def __init__(self, model: str, temperature: float = 0.2, base_url=None, api_key=None,
                 rpm: float = 0.0, num_ctx: int = 8192):
        self.model, self.temperature = model, temperature
        resolved_url = base_url or os.getenv("OPENAI_BASE_URL")
        self.base_url = str(resolved_url or "")
        self._is_gemini = "generativelanguage.googleapis.com" in self.base_url
        self._is_ollama = ("11434" in self.base_url) or ("ollama" in str(api_key or "").lower())
        self.num_ctx = num_ctx
        if rpm == 0.0:
            env_rpm = os.getenv("RATE_LIMIT_RPM", "")
            if env_rpm:
                rpm = float(env_rpm)
            elif self._is_gemini:
                rpm = 12.0  # stay safely below Google AI Studio free-tier 15 RPM limit
        self._pacer = _RateLimiter(rpm)
        self.client = OpenAI(
            base_url=resolved_url,
            api_key=api_key or os.getenv("OPENAI_API_KEY", "EMPTY"),
            max_retries=4, timeout=180)

    def _call_with_backoff(self, fn, **kwargs):
        delay = 15.0
        for attempt in range(6):
            self._pacer.wait()
            try:
                return fn(**kwargs)
            except Exception as e:
                msg = str(e)
                is_rate = ("429" in msg) or ("RateLimitError" in type(e).__name__) or ("RESOURCE_EXHAUSTED" in msg)
                if not is_rate or attempt == 5:
                    raise
                time.sleep(delay)
                delay = min(delay * 1.5, 65.0)

    def chat(self, messages, max_tokens, temperature=None, n=1, json_mode=False, seed=None):
        kw = dict(model=self.model, messages=messages, max_tokens=int(max_tokens),
                  temperature=self.temperature if temperature is None else temperature)
        if json_mode: kw["response_format"] = {"type": "json_object"}
        if self._is_ollama and self.num_ctx:
            kw["extra_body"] = {"options": {"num_ctx": int(self.num_ctx)}}
        if seed is not None and not self._is_gemini:
            kw["seed"] = seed
        t0 = time.perf_counter()
        texts, fins, toks = [], [], []
        pt = ct = 0
        if n == 1 or self._is_gemini or self._is_ollama:
            r = self._call_with_backoff(self.client.chat.completions.create, **kw, n=1)
            texts = [c.message.content or "" for c in r.choices]
            fins = [c.finish_reason for c in r.choices]
            pt = r.usage.prompt_tokens if r.usage else 0
            ct = r.usage.completion_tokens if r.usage else 0
            toks = [ct]
        else:
            try:
                r = self._call_with_backoff(self.client.chat.completions.create, **kw, n=n)
                texts = [c.message.content or "" for c in r.choices]
                fins = [c.finish_reason for c in r.choices]
                pt = r.usage.prompt_tokens if r.usage else 0
                ct = r.usage.completion_tokens if r.usage else 0
                est = [count_tokens(x) for x in texts]; s = sum(est) or 1
                toks = [max(0, round(e * ct / s)) for e in est]
            except Exception:
                texts, fins, toks = [], [], []
                pt = ct = 0

        extra = 0
        while len(texts) < n:
            extra += 1
            k2 = dict(kw, n=1)
            if seed is not None and not self._is_gemini:
                k2["seed"] = seed + extra
            r2 = self._call_with_backoff(self.client.chat.completions.create, **k2)
            texts.append(r2.choices[0].message.content or ""); fins.append(r2.choices[0].finish_reason)
            u_pt = r2.usage.prompt_tokens if r2.usage else 0
            u_ct = r2.usage.completion_tokens if r2.usage else 0
            toks.append(u_ct); pt += u_pt; ct += u_ct
        lat = time.perf_counter() - t0
        reps = [Reply(t, f, k) for t, f, k in zip(texts, fins, toks)]
        return reps, pt, ct, lat

    def embed(self, texts, model):
        r = self._call_with_backoff(self.client.embeddings.create, model=model, input=texts)
        return [d.embedding for d in r.data]


def cost_usd(model, pt, ct):
    pi, po = next((v for k, v in PRICES.items() if model.startswith(k)), (0, 0))
    return pt * pi / 1e6 + ct * po / 1e6
