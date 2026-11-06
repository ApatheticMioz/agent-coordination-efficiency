#!/usr/bin/env python3
"""Command-line evaluation runner for EqualCompute-Bench.

Convenience wrapper around src.run to execute the isomorphic token-budget grid.

Usage:
    # Quick smoke test:
    python scripts/run_experiments.py --n 2 --trials 1 --budgets 2000 --out results/smoke.jsonl

    # Full grid run:
    python scripts/run_experiments.py --model gpt-4o-mini --out results/run1.jsonl --drift
"""

import sys
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from src.run import main

if __name__ == "__main__":
    main()
