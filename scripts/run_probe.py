#!/usr/bin/env python3
"""
Run a lightweight convergence probe for the Top-10 candidates and write CSV.
"""
from pathlib import Path
import json, ast
import mpmath as mp
import pandas as pd
import phase2_investigation1_lis_pslq as pslq

RESULTS_DIR = Path('results')
RESULTS_DIR.mkdir(exist_ok=True)

with open('results/top_candidates.json', 'r', encoding='utf-8') as f:
    top50_raw = json.load(f)

candidates = []
seen = set()
for e in top50_raw:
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
    if len(candidates) >= 10:
        break

PRECISIONS = [50, 100, 200, 400]
N_TERMS = [200, 500, 1000, 2000]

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

from itertools import product
records = []
for i, c in enumerate(candidates):
    ptype = c['ptype']
    params = tuple(c['params'])
    struct = make_structure(ptype)
    for prec, nterm in product(PRECISIONS, N_TERMS):
        try:
            mp.dps = max(50, int(prec))
            val = pslq.series_evaluate(struct, params, n_terms=nterm, prec=prec + 50)
            mp.dps = max(50, int(prec))
            pi_val = mp.pi
            err = abs(val - pi_val)
            rel_err = float(err / abs(pi_val)) if pi_val != 0 else float(err)
            records.append(
                {
                    'index': i,
                    'ptype': ptype,
                    'params': params,
                    'precision': prec,
                    'n_terms': nterm,
                    'rel_error': rel_err,
                    'abs_error': float(err),
                    'ok': True,
                }
            )
        except Exception as e:
            records.append(
                {
                    'index': i,
                    'ptype': ptype,
                    'params': params,
                    'precision': prec,
                    'n_terms': nterm,
                    'ok': False,
                    'error': str(e),
                }
            )

df = pd.DataFrame(records)
fn = RESULTS_DIR / 'top10_convergence_probe.csv'
df.to_csv(fn, index=False)
print('Wrote', fn)
print(df.groupby('index')['rel_error'].min())
