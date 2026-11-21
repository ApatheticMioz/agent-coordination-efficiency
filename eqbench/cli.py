"""Command line:  python -m eqbench <command> ...

  build    materialise and freeze the 3-tier benchmark (JSONL + SHA-256 meta)
  run      execute the grid against a model (resumable)
  analyze  statistics, hypothesis verdicts, figures, LaTeX tables
  audit    budget-compliance and completeness check of a results file
  smoke    offline end-to-end check with fixtures + mock model (no API calls, no cost)
"""
from __future__ import annotations

import argparse
import json
import os
import sys

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from .config import TIERS, Cfg


def _load_config(path):
    if not path:
        return {}
    with open(path) as f:
        if path.endswith((".yaml", ".yml")):
            import yaml

            return yaml.safe_load(f) or {}
        return json.load(f)


def _pick(cli, conf, key, default):
    return cli if cli is not None else conf.get(key, default)


# ------------------------------------------------------------------------- build
def cmd_build(a):
    from .tasks import build_benchmark, save_benchmark

    conf = _load_config(a.config).get("build", {})
    tiers = _pick(a.tiers, conf, "tiers", list(TIERS))
    n = _pick(a.n, conf, "n", 50)
    seed = _pick(a.seed, conf, "seed", 0)
    fever_k = _pick(a.fever_k, conf, "fever_k", 5)
    hd = _pick(a.hotpot_distractors, conf, "hotpot_distractors", 0)
    data_dir = _pick(a.data_dir, conf, "data_dir", None)
    bench = build_benchmark(tiers, n, seed, data_dir, fever_k=fever_k, hotpot_distractors=hd)
    args = {"tiers": tiers, "n": n, "seed": seed, "fever_k": fever_k, "hotpot_distractors": hd,
            "data_dir": data_dir}
    meta = save_benchmark(bench, a.out, args)
    print(json.dumps(meta, indent=2))
    print(f"frozen benchmark -> {a.out}  (sha256 {meta['sha256'][:16]}...)")


# ------------------------------------------------------------------------- run
def _make_llm(a, conf, cache_path, num_ctx):
    from .llm import build_llm

    return build_llm(_pick(a.model, conf, "model", os.getenv("MODEL", "gpt-4o-mini")),
                     base_url=_pick(a.base_url, conf, "base_url", None), api_key=a.api_key,
                     rpm=_pick(a.rpm, conf, "rpm", 0.0), num_ctx=num_ctx,
                     disable_thinking=not a.allow_thinking, cache_path=cache_path,
                     embed_model=_pick(a.embed_model, conf, "embed_model", None),
                     embed_base_url=a.embed_base_url, embed_api_key=a.embed_api_key)


def cmd_run(a):
    from .agents import TOPOLOGIES
    from .runner import run_grid
    from .tokens import tokenizer_info

    full = _load_config(a.config)
    conf = full.get("run", {})
    cdict = dict(full.get("cfg", {}))
    if a.drift:
        cdict["drift"] = True
    cfg = Cfg.from_dict(cdict)
    model = _pick(a.model, conf, "model", os.getenv("MODEL", "gpt-4o-mini"))
    if not tokenizer_info()["exact"] and not model.startswith("mock") and not a.allow_approx_tokenizer:
        sys.exit("[fatal] tiktoken o200k_base could not be loaded (offline?). Budgets would use the 4-chars/token "
                 "approximation and not be comparable to other runs. Fix network/cache (TIKTOKEN_CACHE_DIR) or "
                 "pass --allow-approx-tokenizer.")
    budgets = _pick(a.budgets, conf, "budgets", [1000, 2000, 4000, 8000])
    out = _pick(a.out, conf, "out", "results/run.jsonl")
    cache_path = None if a.no_cache else (a.cache or os.path.join(os.path.dirname(os.path.abspath(out)),
                                                                   "llm_cache.sqlite"))
    llm = _make_llm(a, conf, cache_path, num_ctx=max(budgets) + 4096)
    price = (a.price_in, a.price_out) if a.price_in is not None and a.price_out is not None else None
    stats = run_grid(llm, _pick(a.bench, conf, "bench", "benchmarks/eqbench_v1.jsonl"), out, cfg=cfg,
                     topologies=_pick(a.topologies, conf, "topologies", list(TOPOLOGIES)), budgets=budgets,
                     trials=_pick(a.trials, conf, "trials", 3), threads=_pick(a.threads, conf, "threads", 8),
                     seed=_pick(a.seed, conf, "seed", 0), tiers=_pick(a.tiers, conf, "tiers", None),
                     traces=a.traces or conf.get("traces", False), limit=a.limit,
                     max_consecutive_errors=a.max_consecutive_errors, price=price, argv=sys.argv)
    if stats.get("aborted"):
        sys.exit(2)


# ------------------------------------------------------------------------- analyze / audit
def cmd_analyze(a):
    from .analysis import analyze

    analyze(a.results, outdir=a.out, bench_path=a.bench, margin=a.margin, n_boot=a.boot, seed=a.seed,
            formats=a.formats)


def cmd_audit(a):
    from .analysis import audit

    ok = audit(a.results)
    sys.exit(0 if ok else 1)


# ------------------------------------------------------------------------- smoke
def cmd_smoke(a):
    from .agents import TOPOLOGIES
    from .analysis import analyze, audit
    from .fixtures import write_fixture_data
    from .llm import build_llm
    from .runner import run_grid
    from .tasks import build_benchmark, save_benchmark

    d = a.dir
    data = write_fixture_data(os.path.join(d, "data"))
    bench = build_benchmark(list(TIERS), 4, 0, data, fever_k=3)
    bpath = os.path.join(d, "bench.jsonl")
    save_benchmark(bench, bpath, {"fixture": True})
    out = os.path.join(d, "results", "mock.jsonl")
    for p in (out, out.replace(".jsonl", ".manifest.json")):
        if os.path.exists(p):
            os.remove(p)
    llm = build_llm("mock")
    run_grid(llm, bpath, out, cfg=Cfg(drift=True), topologies=list(TOPOLOGIES), budgets=[1000, 2000, 4000, 8000],
             trials=2, threads=8, seed=0, traces=True)
    assert audit(out), "budget audit failed"
    analyze(out, outdir=os.path.join(d, "results", "analysis"), bench_path=bpath, n_boot=300)
    print(f"\nSMOKE OK -> {d}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="eqbench", description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="build + freeze the benchmark")
    b.add_argument("--config")
    b.add_argument("--tiers", nargs="+", choices=list(TIERS))
    b.add_argument("--n", type=int, help="instances per tier (default 50)")
    b.add_argument("--seed", type=int)
    b.add_argument("--fever-k", type=int, help="claims per D_high instance (default 5)")
    b.add_argument("--hotpot-distractors", type=int, help="distractor paragraphs added per HotpotQA item (default 0)")
    b.add_argument("--data-dir", help="local copies of the datasets (else Hugging Face)")
    b.add_argument("--out", default="benchmarks/eqbench_v1.jsonl")
    b.set_defaults(fn=cmd_build)

    r = sub.add_parser("run", help="run the grid")
    r.add_argument("--config")
    r.add_argument("--bench")
    r.add_argument("--model")
    r.add_argument("--base-url", help="OpenAI-compatible endpoint (vLLM / Ollama / OpenRouter / Gemini ...)")
    r.add_argument("--api-key")
    r.add_argument("--rpm", type=float, help="requests/minute cap (0 = auto)")
    r.add_argument("--tiers", nargs="+", choices=list(TIERS))
    r.add_argument("--topologies", nargs="+")
    r.add_argument("--budgets", nargs="+", type=int)
    r.add_argument("--trials", type=int)
    r.add_argument("--threads", type=int)
    r.add_argument("--seed", type=int)
    r.add_argument("--out")
    r.add_argument("--limit", type=int, help="execute at most this many runs (pilot)")
    r.add_argument("--drift", action="store_true", help="embedding semantic drift per handoff")
    r.add_argument("--embed-model")
    r.add_argument("--embed-base-url")
    r.add_argument("--embed-api-key")
    r.add_argument("--traces", action="store_true", help="save every message to <out>.traces.jsonl")
    r.add_argument("--cache", help="response cache path (default: next to --out)")
    r.add_argument("--no-cache", action="store_true")
    r.add_argument("--allow-thinking", action="store_true", help="do not disable provider 'thinking' modes")
    r.add_argument("--allow-approx-tokenizer", action="store_true")
    r.add_argument("--price-in", type=float, help="USD per 1M input tokens (override)")
    r.add_argument("--price-out", type=float, help="USD per 1M output tokens (override)")
    r.add_argument("--max-consecutive-errors", type=int, default=25)
    r.set_defaults(fn=cmd_run)

    z = sub.add_parser("analyze", help="statistics + figures")
    z.add_argument("results", nargs="+", help="one or more results JSONL files (e.g. one per model)")
    z.add_argument("--out", help="output directory (default: <results dir>/analysis)")
    z.add_argument("--bench", help="frozen benchmark (enables per-dimension / per-label breakdowns)")
    z.add_argument("--margin", type=float, default=0.05, help="equivalence margin for TOST parity (H2)")
    z.add_argument("--boot", type=int, default=5000, help="bootstrap resamples")
    z.add_argument("--seed", type=int, default=0)
    z.add_argument("--formats", nargs="+", default=["pdf", "png"])
    z.set_defaults(fn=cmd_analyze)

    u = sub.add_parser("audit", help="budget compliance check")
    u.add_argument("results", nargs="+")
    u.set_defaults(fn=cmd_audit)

    s = sub.add_parser("smoke", help="offline end-to-end check (mock model)")
    s.add_argument("--dir", default="smoke_out")
    s.set_defaults(fn=cmd_smoke)

    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
