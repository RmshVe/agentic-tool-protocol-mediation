
from __future__ import annotations
import argparse
from datetime import datetime
from pathlib import Path
from .experiment import run_experiment

def main() -> None:
    p = argparse.ArgumentParser(description='Run protocol-mediated tool integration experiment')
    p.add_argument('--runs-per-architecture', type=int, default=120)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--out', type=Path, default=Path('results'))
    args = p.parse_args()
    out_dir = args.out / ('run_' + datetime.now().strftime('%Y%m%d_%H%M%S'))
    paths = run_experiment(args.runs_per_architecture, args.seed, out_dir)
    print(f'Experiment completed: {out_dir}')
    for k,v in paths.items(): print(f'{k}: {v}')

if __name__ == '__main__': main()
