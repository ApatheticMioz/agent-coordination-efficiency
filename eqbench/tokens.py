"""Canonical tokenizer used by the budget ledger.

Every token the ledger charges (inputs, reasoning, coordination, output) is counted with ONE
model-agnostic tokenizer (tiktoken ``o200k_base``). This keeps the budget B identical across
topologies *and* across serving models whose native tokenizers differ (GPT-4o vs. Qwen vs. Llama).
Provider-reported usage is logged separately and used only for monetary cost.

If the encoding cannot be loaded (offline machine), a deterministic ~4 chars/token approximation is
used. Real experiments refuse to start with the approximation unless explicitly allowed
(``--allow-approx-tokenizer``), because approximate counts would make budgets non-comparable with
other runs.
"""
from __future__ import annotations

import math
import os
import threading

ENCODING_NAME = os.getenv("EQBENCH_TOKENIZER", "o200k_base")

_ENC = None
_EXACT = False
_LOADED = False
_LOCK = threading.Lock()


def _load():
    global _ENC, _EXACT, _LOADED
    if _LOADED:
        return
    with _LOCK:
        if _LOADED:
            return
        if os.getenv("EQBENCH_FORCE_APPROX_TOKENIZER") != "1":
            try:
                import tiktoken

                _ENC = tiktoken.get_encoding(ENCODING_NAME)
                _EXACT = True
            except Exception:  # offline / blocked download
                _ENC, _EXACT = None, False
        _LOADED = True


def tokenizer_info() -> dict:
    _load()
    return {"name": ENCODING_NAME if _EXACT else "approx-4chars", "exact": _EXACT}


def count_tokens(text: str | None) -> int:
    if not text:
        return 0
    _load()
    if _ENC is not None:
        return len(_ENC.encode(text, disallowed_special=()))
    return int(math.ceil(len(text) / 4))


def truncate_tokens(text: str | None, n: int) -> str:
    """Keep the first ``n`` canonical tokens of ``text`` (guaranteed count_tokens(result) <= n)."""
    if not text or n <= 0:
        return ""
    _load()
    if _ENC is None:
        return text[: 4 * n]
    ids = _ENC.encode(text, disallowed_special=())
    if len(ids) <= n:
        return text
    k = n
    out = _ENC.decode(ids[:k])
    while k > 0 and count_tokens(out) > n:  # re-encoding a decoded prefix can merge differently
        k -= 1
        out = _ENC.decode(ids[:k])
    return out


def tail_tokens(text: str | None, n: int) -> str:
    """Keep the last ``n`` canonical tokens of ``text`` (guaranteed count_tokens(result) <= n)."""
    if not text or n <= 0:
        return ""
    _load()
    if _ENC is None:
        return text[-4 * n:]
    ids = _ENC.encode(text, disallowed_special=())
    if len(ids) <= n:
        return text
    k = n
    out = _ENC.decode(ids[-k:])
    while k > 0 and count_tokens(out) > n:
        k -= 1
        out = _ENC.decode(ids[-k:]) if k else ""
    return out
