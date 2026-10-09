#!/usr/bin/env python3
"""
pslq_split_jobs.py

Generate N JSON job files splitting the full parameter grid into chunks.
Each job file contains a list of jobs: {"ptype": int, "params": [...]}

Usage:
  python scripts/pslq_split_jobs.py --chunks 10 --a 1,2,4 --b 1,3,4,5 --pattern-types 1,2,3,4 --out-dir scripts/jobs

"""
import argparse
import itertools
import json
from pathlib import Path


def parse_args():
    p = argparse.ArgumentParser(description="Split PSLQ parameter grid into N job files")
    p.add_argument("--chunks", type=int, default=4, help="number of chunks/jobs to create")
    p.add_argument("--a", type=str, default="1,2,4", help="comma list of a values")
    p.add_argument("--b", type=str, default="1,3,4,5,6,7,8,9,11,13,14,15,16", help="comma list of b values")
    p.add_argument("--pattern-types", type=str, default="1,2,3,4", help="pattern types to include")
    p.add_argument("--out-dir", type=str, default="scripts/jobs", help="directory to write job files")
    return p.parse_args()


def gen_all_jobs(a_vals, b_vals, pattern_types):
    for ptype in pattern_types:
        if ptype == 1:
            for a, b in itertools.product(a_vals, b_vals):
                yield {"ptype": 1, "params": [a, b]}
        elif ptype == 2:
            for a1, b1, a2, b2 in itertools.product(a_vals, b_vals, a_vals, b_vals):
                yield {"ptype": 2, "params": [a1, b1, a2, b2]}
        elif ptype == 3:
            for a1, b1, a2, b2, a3, b3 in itertools.product(a_vals, b_vals, a_vals, b_vals, a_vals, b_vals):
                yield {"ptype": 3, "params": [a1, b1, a2, b2, a3, b3]}
        elif ptype == 4:
            for a1, b1, a2, b2, a3, b3, a4, b4 in itertools.product(a_vals, b_vals, a_vals, b_vals, a_vals, b_vals, a_vals, b_vals):
                yield {"ptype": 4, "params": [a1, b1, a2, b2, a3, b3, a4, b4]}


def main():
    args = parse_args()
    a_vals = [int(x) for x in args.a.split(",") if x.strip()]
    b_vals = [int(x) for x in args.b.split(",") if x.strip()]
    pattern_types = [int(x) for x in args.pattern_types.split(",") if x.strip()]

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    all_jobs = list(gen_all_jobs(a_vals, b_vals, pattern_types))
    total = len(all_jobs)
    if total == 0:
        print("No jobs generated. Check a/b/pattern-types.")
        return

    chunk_size = (total + args.chunks - 1) // args.chunks

    print(f"Total jobs: {total}. Writing {args.chunks} chunks, ~{chunk_size} jobs each.")

    for i in range(args.chunks):
        start = i * chunk_size
        end = min(start + chunk_size, total)
        chunk = all_jobs[start:end]
        fname = out_dir / f"params_chunk_{i+1:03d}.json"
        with open(fname, "w") as f:
            json.dump(chunk, f, indent=2)
        print(f"Wrote {len(chunk)} jobs to {fname}")

    print("Done.")


if __name__ == '__main__':
    main()
