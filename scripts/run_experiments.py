#!/usr/bin/env python3
"""Full paper pipeline in one command (build -> run -> audit -> analyze).

    python scripts/run_experiments.py --model gpt-4o-mini
    python scripts/run_experiments.py --model Qwen/Qwen2.5-32B-Instruct --base-url http://localhost:8000/v1
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sh(*args):
    print("$ eqbench", " ".join(args), flush=True)
    r = subprocess.run([sys.executable, "-m", "eqbench", *args], cwd=ROOT)
    if r.returncode:
        sys.exit(r.returncode)


ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--base-url")
ap.add_argument("--config", default="configs/paper.yaml")
ap.add_argument("--data-dir")
a, extra = ap.parse_known_args()
bench = "benchmarks/eqbench_v1.jsonl"
tag = a.model.replace("/", "_").replace(":", "_")
out = f"results/{tag}/run.jsonl"
if not os.path.exists(os.path.join(ROOT, bench)):
    sh("build", "--config", a.config, "--out", bench, *(["--data-dir", a.data_dir] if a.data_dir else []))
sh("run", "--config", a.config, "--bench", bench, "--model", a.model, "--out", out,
   *(["--base-url", a.base_url] if a.base_url else []), *extra)
sh("audit", out)
sh("analyze", out, "--bench", bench)
