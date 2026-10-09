#!/usr/bin/env python3
"""
pslq_extended.py

Configurable runner for extended PSLQ searches based on
`phase2_investigation1_lis_pslq.py`.

Usage example:
  python scripts/pslq_extended.py --precision 300 --n_terms 20000 \
      --a 1,2,4 --b 1,3,4,5,6,7,8,9,11,13,14,15,16 --max-combos 1000 \
      --out logs/pslq_extended.log

"""
import argparse
import itertools
import json
import time
from datetime import datetime
from pathlib import Path

import phase2_investigation1_lis_pslq as pslq
from mpmath import mp


def parse_args():
    p = argparse.ArgumentParser(description="Extended PSLQ runner")
    p.add_argument("--precision", type=int, default=200, help="mp.dps precision")
    p.add_argument("--n_terms", type=int, default=10000, help="terms per series")
    p.add_argument("--a", type=str, default="1,2,4", help="comma list of a values")
    p.add_argument(
        "--b",
        type=str,
        default="1,3,4,5,6,7,8,9,11,13,14,15,16",
        help="comma list of b values",
    )
    p.add_argument(
        "--pattern-types",
        type=str,
        default="1,2,3,4",
        help="comma list of pattern types to try (1..4)",
    )
    p.add_argument("--max-combos", type=int, default=1000, help="cap total tested combos")
    p.add_argument("--out", type=str, default=None, help="log file (defaults to logs/pslq_ext_<ts>.log)")
    p.add_argument("--param-file", type=str, default=None, help="JSON file with explicit list of parameter jobs")
    return p.parse_args()


def gen_param_sets(a_vals, b_vals, pattern_type, cap):
    """Generate parameter tuples for each pattern type. Cap total outputs."""
    if pattern_type == 1:
        # (a,b)
        prod = itertools.product(a_vals, b_vals)
        for i, (a, b) in enumerate(prod):
            if i >= cap:
                break
            yield (a, b)
    elif pattern_type == 2:
        # (a1,b1,a2,b2)
        prod = itertools.product(a_vals, b_vals, a_vals, b_vals)
        for i, tup in enumerate(prod):
            if i >= cap:
                break
            yield tup
    elif pattern_type == 3:
        # (a1,b1,a2,b2,a3,b3)
        prod = itertools.product(a_vals, b_vals, a_vals, b_vals, a_vals, b_vals)
        for i, tup in enumerate(prod):
            if i >= cap:
                break
            yield tup
    elif pattern_type == 4:
        # (a1,b1,a2,b2,a3,b3,a4,b4)
        prod = itertools.product(a_vals, b_vals, a_vals, b_vals, a_vals, b_vals, a_vals, b_vals)
        for i, tup in enumerate(prod):
            if i >= cap:
                break
            yield tup
    else:
        return


def main():
    args = parse_args()
    mp.dps = max(50, args.precision)

    a_vals = [int(x) for x in args.a.split(",") if x.strip()]
    b_vals = [int(x) for x in args.b.split(",") if x.strip()]
    pattern_types = [int(x) for x in args.pattern_types.split(",") if x.strip()]

    out_path = Path(args.out) if args.out else Path("logs") / f"pslq_ext_{datetime.utcnow():%Y%m%d_%H%M%S}.log"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    meta = {
        "precision": args.precision,
        "n_terms": args.n_terms,
        "a_vals": a_vals,
        "b_vals": b_vals,
        "pattern_types": pattern_types,
        "max_combos": args.max_combos,
        "started_at": datetime.utcnow().isoformat() + "Z",
    }

    combos_tested = 0
    results = {"hits": [], "non_hits": []}

    t0 = time.time()
    with open(out_path, "w") as fout:
        fout.write("Extended PSLQ run\n")
        fout.write(json.dumps(meta, indent=2) + "\n\n")

        # If a param-file is provided, load explicit job list (list of {ptype:int, params: [...]})
        if args.param_file:
            with open(args.param_file, 'r') as pf:
                job_list = json.load(pf)

            fout.write(f"Loaded {len(job_list)} explicit jobs from {args.param_file}\n")
            fout.write("-" * 60 + "\n")

            for job in job_list:
                ptype = int(job.get('ptype'))
                params = tuple(job.get('params'))
                combos_tested += 1
                pattern_def = None
                if ptype == 1:
                    pattern_def = {"name": "Type 1: Single Rational", "structure": lambda k, a, b: a / (10 * k + b)}
                elif ptype == 2:
                    pattern_def = {"name": "Type 2: Double Rational", "structure": lambda k, a1, b1, a2, b2: a1 / (10 * k + b1) - a2 / (10 * k + b2)}
                elif ptype == 3:
                    pattern_def = {"name": "Type 3: Triple Rational", "structure": lambda k, a1, b1, a2, b2, a3, b3: (a1 / (10 * k + b1) - a2 / (10 * k + b2) - a3 / (10 * k + b3))}
                elif ptype == 4:
                    pattern_def = {"name": "Type 4: Quadruple Rational", "structure": lambda k, a1, b1, a2, b2, a3, b3, a4, b4: (a1 / (10 * k + b1) - a2 / (10 * k + b2) - a3 / (10 * k + b3) - a4 / (10 * k + b4))}
                else:
                    fout.write(f"  Unknown pattern type: {ptype}\n")
                    continue

                try:
                    series_val = pslq.series_evaluate(pattern_def["structure"], params, n_terms=args.n_terms, prec=args.precision + 50)
                    mp.dps = args.precision
                    pi_val = mp.pi
                    error = abs(series_val - pi_val)
                    rel_error = float(error / abs(pi_val)) if pi_val != 0 else float(error)

                    is_valid = rel_error < 1e-30
                    entry = {"pattern": pattern_def["name"], "params": params, "error": rel_error}
                    if is_valid:
                        results["hits"].append(entry)
                        fout.write(f"  Params {params}: ✓ HIT (error: {rel_error:.2e})\n")
                    else:
                        results["non_hits"].append(entry)
                        fout.write(f"  Params {params}: ✗ No (error: {rel_error:.2e})\n")
                except Exception as e:
                    fout.write(f"  Params {params}: ERROR - {e}\n")
                    results["non_hits"].append({"pattern": pattern_def["name"], "params": params, "error": str(e)})
        else:
            # Iterate pattern types
            for ptype in pattern_types:
                fout.write(f"Testing pattern type {ptype}\n")
                fout.write("-" * 60 + "\n")

                # per-type cap to avoid explosion
                per_type_cap = max(1, args.max_combos // max(1, len(pattern_types)))

                for params in gen_param_sets(a_vals, b_vals, ptype, per_type_cap):
                    combos_tested += 1
                    # Map params to a callable pattern function like in original module
                    if ptype == 1:
                        pattern_def = {
                            "name": "Type 1: Single Rational",
                            "structure": lambda k, a, b: a / (10 * k + b),
                        }
                    elif ptype == 2:
                        pattern_def = {
                            "name": "Type 2: Double Rational",
                            "structure": lambda k, a1, b1, a2, b2: a1 / (10 * k + b1) - a2 / (10 * k + b2),
                        }
                    elif ptype == 3:
                        pattern_def = {
                            "name": "Type 3: Triple Rational",
                            "structure": lambda k, a1, b1, a2, b2, a3, b3: (
                                a1 / (10 * k + b1) - a2 / (10 * k + b2) - a3 / (10 * k + b3)
                            ),
                        }
                    elif ptype == 4:
                        pattern_def = {
                            "name": "Type 4: Quadruple Rational",
                            "structure": lambda k, a1, b1, a2, b2, a3, b3, a4, b4: (
                                a1 / (10 * k + b1)
                                - a2 / (10 * k + b2)
                                - a3 / (10 * k + b3)
                                - a4 / (10 * k + b4)
                            ),
                        }
                    else:
                        continue

                    try:
                        # Use series evaluation from original module but with our n_terms/precision
                        series_val = pslq.series_evaluate(pattern_def["structure"], params, n_terms=args.n_terms, prec=args.precision + 50)
                        # Compare with pi
                        mp.dps = args.precision
                        pi_val = mp.pi
                        error = abs(series_val - pi_val)
                        rel_error = float(error / abs(pi_val)) if pi_val != 0 else float(error)

                        is_valid = rel_error < 1e-30
                        entry = {"pattern": pattern_def["name"], "params": params, "error": rel_error}
                        if is_valid:
                            results["hits"].append(entry)
                            fout.write(f"  Params {params}: ✓ HIT (error: {rel_error:.2e})\n")
                        else:
                            results["non_hits"].append(entry)
                            fout.write(f"  Params {params}: ✗ No (error: {rel_error:.2e})\n")

                    except Exception as e:
                        fout.write(f"  Params {params}: ERROR - {e}\n")
                        results["non_hits"].append({"pattern": pattern_def["name"], "params": params, "error": str(e)})

        t1 = time.time()
        meta["combos_tested"] = combos_tested
        meta["duration_s"] = t1 - t0
        meta["finished_at"] = datetime.utcnow().isoformat() + "Z"
        fout.write("\nSUMMARY:\n")
        fout.write(json.dumps({"meta": meta, "hits": results["hits"], "non_hits_count": len(results["non_hits"])}, indent=2))

    print(f"Extended PSLQ run complete. Tested {combos_tested} combos.")
    print(f"Log written to {out_path}")


if __name__ == "__main__":
    main()
