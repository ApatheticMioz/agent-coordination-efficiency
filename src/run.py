"""Run the full grid:  python -m eqbench.run --model gpt-4o-mini --out results/run1.jsonl"""
from __future__ import annotations
import argparse, json, os, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from .core import LLM, Cfg
    from .tasks import build_benchmark
    from .agents import run_instance, TOPOLOGIES
except ImportError:
    from core import LLM, Cfg
    from tasks import build_benchmark
    from agents import run_instance, TOPOLOGIES


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=os.getenv("MODEL", "gpt-4o-mini"))
    ap.add_argument("--base-url", default=None, help="OpenAI-compatible server (vLLM/Ollama for local Qwen)")
    ap.add_argument("--tiers", nargs="+", default=["low", "med", "high"])
    ap.add_argument("--topologies", nargs="+", default=list(TOPOLOGIES))
    ap.add_argument("--budgets", nargs="+", type=int, default=[1000, 2000, 4000, 8000])
    ap.add_argument("--n", type=int, default=50, help="instances per tier")
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--threads", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fever-path", default=None)
    ap.add_argument("--drift", action="store_true")
    ap.add_argument("--out", default="results/run.jsonl")
    a = ap.parse_args()

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    cfg = Cfg(drift=a.drift)
    llm = LLM(a.model, cfg.temperature, base_url=a.base_url)
    bench = build_benchmark(a.tiers, a.n, a.seed, a.fever_path)
    with open(a.out.replace(".jsonl", "_benchmark.jsonl"), "w") as f:
        for ts in bench.values():
            for t in ts: f.write(json.dumps({"id": t.id, "tier": t.tier, "prompt": t.full_prompt(), "gold": t.gold}) + "\n")

    done = set()
    if os.path.exists(a.out):
        for l in open(a.out):
            r = json.loads(l)
            if not r.get("error"): done.add((r["task_id"], r["topology"], r["budget"], r["trial"]))
    jobs = [(t, topo, B, tr) for ts in bench.values() for t in ts for topo in a.topologies
            for B in a.budgets for tr in range(a.trials) if (t.id, topo, B, tr) not in done]
    print(f"{len(jobs)} runs to execute ({len(done)} already done)")
    lock = threading.Lock()
    with open(a.out, "a") as out, ThreadPoolExecutor(a.threads) as ex:
        futs = [ex.submit(run_instance, llm, t, topo, B, tr, cfg, 1000 * tr + (hash(t.id) % 997)) for t, topo, B, tr in jobs]
        for f in tqdm(as_completed(futs), total=len(futs)):
            r = f.result()
            with lock:
                out.write(json.dumps(r) + "\n"); out.flush()


if __name__ == "__main__":
    main()
