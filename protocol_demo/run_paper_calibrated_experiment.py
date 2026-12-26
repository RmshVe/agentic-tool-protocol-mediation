from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from .calibrated_experiment import run_paper_calibrated_experiment


def main() -> None:
    parser = argparse.ArgumentParser(description="Run paper-calibrated protocol mediation experiment.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("results_paper_calibrated"))
    args = parser.parse_args()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = args.out / f"run_{timestamp}"
    paths = run_paper_calibrated_experiment(out_dir=out_dir, seed=args.seed)

    print(f"Paper-calibrated experiment completed: {out_dir}")
    for name, path in paths.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
