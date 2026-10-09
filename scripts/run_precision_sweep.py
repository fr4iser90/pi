#!/usr/bin/env python3
"""
Run a precision sweep for top candidates at fixed n_terms.

Usage:
  python scripts/run_precision_sweep.py --top 50 --nterms 20000 --precisions 200,400,600,800 --out results/top50_precision_sweep.csv

Produces CSV and saves a summary plot to `results/plots/top50_precision_sweep.png`.
"""
from pathlib import Path
import json, ast
import argparse
import mpmath as mp
import phase2_investigation1_lis_pslq as pslq
import pandas as pd
import matplotlib.pyplot as plt
from itertools import product


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--top', type=int, default=50)
    p.add_argument('--nterms', type=int, default=20000)
    p.add_argument('--precisions', type=str, default='200,400,600,800')
    p.add_argument('--out', type=str, default='results/top_precision_sweep.csv')
    return p.parse_args()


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


def main():
    args = parse_args()
    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    plots_dir = Path('results/plots')
    plots_dir.mkdir(parents=True, exist_ok=True)

    precisions = [int(x) for x in args.precisions.split(',') if x.strip()]
    candidates = load_top_candidates(args.top)
    records = []

    print(f'Precision sweep for {len(candidates)} candidates; n_terms={args.nterms}; precisions={precisions}')

    for i, c in enumerate(candidates):
        ptype = c['ptype']
        params = tuple(c['params'])
        struct = make_structure(ptype)
        for prec in precisions:
            try:
                mp.dps = max(50, int(prec))
                val = pslq.series_evaluate(struct, params, n_terms=args.nterms, prec=prec + 100)
                mp.dps = max(50, int(prec))
                pi_val = mp.pi
                err = abs(val - pi_val)
                rel_err = float(err / abs(pi_val)) if pi_val != 0 else float(err)
                records.append({'index': i, 'ptype': ptype, 'params': params, 'precision': prec, 'n_terms': args.nterms, 'rel_error': rel_err, 'abs_error': float(err), 'ok': True})
                print(f'cand {i} prec={prec} rel_err={rel_err:.3e}')
            except Exception as e:
                records.append({'index': i, 'ptype': ptype, 'params': params, 'precision': prec, 'n_terms': args.nterms, 'ok': False, 'error': str(e)})
                print(f'cand {i} prec={prec} ERROR: {e}')

    import pandas as pd
    df = pd.DataFrame(records)
    df.to_csv(outp, index=False)
    print('Wrote', outp)

    # simple plot: rel_error vs precision for first 10 candidates
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 6))
    for idx, g in df.groupby('index'):
        if idx >= 10:
            break
        ax.plot(g['precision'], g['rel_error'], marker='o', label=f'cand_{idx}')
    ax.set_yscale('log')
    ax.set_xlabel('precision (mp.dps)')
    ax.set_ylabel('relative error (log)')
    ax.set_title('Precision sweep: error vs precision for top candidates')
    ax.legend()
    fig.savefig(plots_dir / 'top_precision_sweep.png', bbox_inches='tight')
    print('Saved plot to', plots_dir / 'top_precision_sweep.png')


if __name__ == '__main__':
    main()
