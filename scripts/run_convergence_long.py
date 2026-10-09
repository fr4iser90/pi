#!/usr/bin/env python3
"""
Run longer convergence tests for top candidates.

Writes a CSV with rows: index, ptype, params, precision, n_terms, rel_error, abs_error, ok, error

Usage:
  python scripts/run_convergence_long.py --top 10 --precision 500 --nterms 2000,5000,10000,20000 --out results/top10_long_convergence.csv
"""
import argparse
from pathlib import Path
import json, ast
import mpmath as mp
import pandas as pd
import phase2_investigation1_lis_pslq as pslq
from itertools import product


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--top', type=int, default=10, help='number of top candidates to test')
    p.add_argument('--precision', type=int, default=500)
    p.add_argument('--nterms', type=str, default='2000,5000,10000,20000')
    p.add_argument('--out', type=str, default='results/top_long_convergence.csv')
    return p.parse_args()


def make_structure(ptype):
    if ptype == 1:
        return lambda k, a, b: a / (10 * k + b)
    if ptype == 2:
        return lambda k, a1, b1, a2, b2: a1 / (10 * k + b1) - a2 / (10 * k + b2)
    if ptype == 3:
        return lambda k, a1, b1, a2, b2, a3, b3: (a1 / (10 * k + b1) - a2 / (10 * k + b2) - a3 / (10 * k + b3))
    if ptype == 4:
        return lambda k, a1, b1, a2, b2, a3, b3, a4, b4: (
            a1 / (10 * k + b1)
            - a2 / (10 * k + b2)
            - a3 / (10 * k + b3)
            - a4 / (10 * k + b4)
        )
    raise ValueError('unknown')


def load_top_candidates(limit):
    fn = Path('results/top_candidates.json')
    if not fn.exists():
        raise FileNotFoundError(fn)
    with open(fn, 'r', encoding='utf-8') as f:
        raw = json.load(f)
    candidates = []
    seen = set()
    for e in raw:
        pstr = e.get('params')
        try:
            tup = ast.literal_eval(pstr)
        except Exception:
            continue
        if tup in seen:
            continue
        seen.add(tup)
        plen = len(tup)
        if plen == 2:
            ptype = 1
        elif plen == 4:
            ptype = 2
        elif plen == 6:
            ptype = 3
        elif plen == 8:
            ptype = 4
        else:
            continue
        candidates.append({'ptype': ptype, 'params': list(tup)})
        if len(candidates) >= limit:
            break
    return candidates


def main():
    args = parse_args()
    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)

    nterms = [int(x) for x in args.nterms.split(',') if x.strip()]
    candidates = load_top_candidates(args.top)
    records = []

    print(f'Running convergence for {len(candidates)} candidates, precision={args.precision}, nterms={nterms}')

    for i, c in enumerate(candidates):
        ptype = c['ptype']
        params = tuple(c['params'])
        struct = make_structure(ptype)
        for nterm in nterms:
            try:
                mp.dps = max(50, int(args.precision))
                val = pslq.series_evaluate(struct, params, n_terms=nterm, prec=args.precision + 100)
                mp.dps = max(50, int(args.precision))
                pi_val = mp.pi
                err = abs(val - pi_val)
                rel_err = float(err / abs(pi_val)) if pi_val != 0 else float(err)
                records.append({'index': i, 'ptype': ptype, 'params': params, 'precision': args.precision, 'n_terms': nterm, 'rel_error': rel_err, 'abs_error': float(err), 'ok': True})
                print(f'cand {i} n_terms={nterm} rel_err={rel_err:.3e}')
            except Exception as e:
                records.append({'index': i, 'ptype': ptype, 'params': params, 'precision': args.precision, 'n_terms': nterm, 'ok': False, 'error': str(e)})
                print(f'cand {i} n_terms={nterm} ERROR: {e}')

    import pandas as pd
    df = pd.DataFrame(records)
    df.to_csv(outp, index=False)
    print('Wrote', outp)


if __name__ == '__main__':
    main()
