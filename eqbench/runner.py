"""Grid runner: tasks x topologies x budgets x trials, resumable, auditable.

Design choices that matter for the paper:
  * Common random numbers: the seed depends only on (global seed, task, trial), so every topology
    and budget sees the same seed for the same instance/trial -> tighter paired comparisons.
  * Instance-blocked job order (trial -> task -> budget -> topology): if a run is stopped early,
    whatever finished forms complete paired blocks instead of a few fully-finished cells.
  * Resume is keyed by (model, task, topology, budget, trial); errored rows are retried. A results
    file refuses rows from a different config / prompt set / benchmark (different experiment).
  * A manifest records argv, config, prompts hash, benchmark SHA, tokenizer, versions, host.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import __version__
from .agents import TOPOLOGIES, prompts_hash, run_instance
from .config import Cfg
from .llm import BaseLLM
from .tasks import load_benchmark
from .tokens import tokenizer_info


def stable_seed(global_seed: int, task_id: str, trial: int) -> int:
    h = hashlib.sha256(f"{global_seed}|{task_id}|{trial}".encode()).hexdigest()
    return int(h[:8], 16) % (2 ** 31 - 1)


def read_rows(path: str) -> list[dict]:
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as f:
        for i, l in enumerate(f):
            l = l.strip()
            if not l:
                continue
            try:
                rows.append(json.loads(l))
            except json.JSONDecodeError:
                print(f"[warn] {path}:{i + 1}: skipping truncated/corrupt line (likely an interrupted write)")
    return rows


def _versions() -> dict:
    out = {"python": sys.version.split()[0], "eqbench": __version__}
    for m in ("openai", "tiktoken", "numpy", "pandas", "scipy", "statsmodels"):
        try:
            out[m] = __import__(m).__version__
        except Exception:
            out[m] = None
    return out


def _git_commit() -> str | None:
    try:
        import subprocess

        r = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=5,
                           cwd=os.path.dirname(os.path.abspath(__file__)))
        return r.stdout.strip() or None
    except Exception:
        return None


def run_grid(llm: BaseLLM, bench_path: str, out: str, *, cfg: Cfg, topologies, budgets, trials: int,
             threads: int = 8, seed: int = 0, tiers=None, traces: bool = False, limit: int | None = None,
             max_consecutive_errors: int = 25, price=None, argv=None, log=print) -> dict:
    tasks, bmeta = load_benchmark(bench_path)
    if tiers:
        tasks = [t for t in tasks if t.tier in tiers]
    unknown = [t for t in topologies if t not in TOPOLOGIES]
    if unknown:
        raise ValueError(f"unknown topologies {unknown}; choose from {list(TOPOLOGIES)}")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    stem = out[:-6] if out.endswith(".jsonl") else out
    run_meta = {"cfg_hash": cfg.hash(), "prompts_hash": prompts_hash(), "bench_sha": bmeta["sha256"],
                "eqbench_version": __version__}

    # ---- resume
    done, foreign = set(), 0
    for r in read_rows(out):
        same = all(r.get(k) == v for k, v in run_meta.items() if k != "eqbench_version")
        if not same:
            foreign += 1
            continue
        if not r.get("error"):
            done.add((r["model"], r["task_id"], r["topology"], r["budget"], r["trial"]))
    if foreign:
        raise RuntimeError(f"{out} already holds {foreign} rows from a different config/prompts/benchmark. "
                           "Use a new --out file per experiment.")

    # ---- manifest
    mpath = stem + ".manifest.json"
    manifest = json.load(open(mpath)) if os.path.exists(mpath) else {"sessions": []}
    manifest.update({"benchmark": {"path": os.path.abspath(bench_path), **bmeta}, "cfg": cfg.to_dict(),
                     **run_meta, "llm": llm.describe(), "tokenizer": tokenizer_info(),
                     "topologies": list(topologies), "budgets": list(budgets), "trials": trials, "seed": seed})
    manifest["sessions"].append({"started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "argv": argv or sys.argv,
                                 "host": platform.node(), "platform": platform.platform(), "versions": _versions(),
                                 "git_commit": _git_commit(), "threads": threads})
    with open(mpath, "w") as f:
        json.dump(manifest, f, indent=2, default=str)

    # ---- jobs (instance-blocked order)
    order = list(tasks)
    random.Random(f"order|{seed}").shuffle(order)
    jobs = [(t, topo, B, tr) for tr in range(trials) for t in order for B in budgets for topo in topologies
            if (llm.model, t.id, topo, B, tr) not in done]
    if limit:
        jobs = jobs[:limit]
    log(f"{len(jobs)} runs to execute ({len(done)} already done) | model={llm.model} cfg={run_meta['cfg_hash']} "
        f"bench={bmeta['sha256'][:12]} tokenizer={tokenizer_info()['name']}")
    if not jobs:
        return {"executed": 0, "errors": 0, "done": len(done)}

    lock = threading.Lock()
    stats = {"executed": 0, "errors": 0, "consecutive_errors": 0, "cost_usd": 0.0}
    tpath = stem + ".traces.jsonl"
    try:
        from tqdm import tqdm
    except ImportError:  # pragma: no cover
        tqdm = None

    def work(job):
        t, topo, B, tr = job
        row, trace = run_instance(llm, t, topo, B, tr, cfg, stable_seed(seed, t.id, tr), trace=traces, price=price)
        row.update(run_meta)
        row["ts"] = time.time()
        return row, trace

    fout = open(out, "a", encoding="utf-8")
    ftr = open(tpath, "a", encoding="utf-8") if traces else None
    ex = ThreadPoolExecutor(max(1, threads))
    aborted = None
    try:
        futs = [ex.submit(work, j) for j in jobs]
        it = as_completed(futs)
        bar = tqdm(it, total=len(futs), smoothing=0.05) if tqdm else it
        for f in bar:
            row, trace = f.result()
            with lock:
                fout.write(json.dumps(row, default=str) + "\n")
                fout.flush()
                if ftr and trace:
                    ftr.write(json.dumps(trace, default=str) + "\n")
                    ftr.flush()
                stats["executed"] += 1
                stats["cost_usd"] += row.get("cost_usd") or 0.0
                if row["error"]:
                    stats["errors"] += 1
                    stats["consecutive_errors"] += 1
                    if stats["consecutive_errors"] in (1, 5) or stats["consecutive_errors"] % 25 == 0:
                        log(f"[error] {row['task_id']} {row['topology']} B={row['budget']}: {row['error']}")
                else:
                    stats["consecutive_errors"] = 0
                if tqdm:
                    bar.set_postfix(err=stats["errors"], usd=f"{stats['cost_usd']:.3f}")
                if max_consecutive_errors and stats["consecutive_errors"] >= max_consecutive_errors:
                    aborted = f"{stats['consecutive_errors']} consecutive errors (last: {row['error']})"
                    break
    except KeyboardInterrupt:
        aborted = "interrupted by user"
    finally:
        ex.shutdown(wait=aborted is None, cancel_futures=True)
        fout.close()
        if ftr:
            ftr.close()
    if aborted:
        log(f"[abort] {aborted}. Completed rows are saved; re-run the same command to resume.")
    log(f"executed={stats['executed']} errors={stats['errors']} api_cost=${stats['cost_usd']:.4f} -> {out}")
    stats["aborted"] = aborted
    return stats
