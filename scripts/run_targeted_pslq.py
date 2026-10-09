#!/usr/bin/env python3
"""Run targeted PSLQ (mpmath) for top candidates using a fixed basis.

Writes JSON results with any found integer relations.
"""
import json
from pathlib import Path
import argparse
import mpmath as mp
import phase2_investigation1_lis_pslq as pslq_mod


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--top', type=int, default=3)
    p.add_argument('--precision', type=int, default=3000)
    p.add_argument('--n_terms', type=int, default=20000)
    p.add_argument('--out', type=str, default='results/pslq_targeted_topN.json')
    return p.parse_args()


def load_top_candidates(limit):
    fn = Path('results/top_candidates.json')
    if not fn.exists():
        raise FileNotFoundError(fn)
    raw = json.loads(fn.read_text(encoding='utf-8'))
    import ast
    seen = set()
    out = []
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
        out.append({'ptype': ptype, 'params': list(tup), 'orig': e})
        if len(out) >= limit:
            break
    return out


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


def run_targeted_pslq(top=3, precision=3000, n_terms=20000, outpath='results/pslq_targeted_topN.json'):
    mp.dps = max(50, precision)
    candidates = load_top_candidates(top)
    results = []
    for i, cand in enumerate(candidates):
        ptype = cand['ptype']
        params = tuple(cand['params'])
        struct = make_structure(ptype)
        print(f"[{i}] evaluating candidate ptype={ptype} params={params}")
        # compute series value at high precision
        val = pslq_mod.series_evaluate(struct, params, n_terms=n_terms, prec=precision + 200)
        mp.dps = precision
        # build basis vector: val, pi, log(2), zeta(3), EulerGamma, sqrt(2), 1
        v = [val, mp.pi, mp.log(2), mp.zeta(3), mp.euler, mp.sqrt(2), mp.mpf(1)]
        # run PSLQ
        try:
            coeffs = mp.pslq(v, tol=None, maxcoeff=10**8, maxsteps=200)
        except Exception as e:
            coeffs = None
            err = str(e)
        entry = {'index': i, 'ptype': ptype, 'params': params, 'rel_error': float(abs(val-mp.pi)/abs(mp.pi)), 'pslq_coeffs': coeffs}
        if coeffs is not None:
            # compute linear combination value and residual
            # coefficients correspond to v order
            comb = mp.mpf(0)
            for c, vi in zip(coeffs, v):
                comb += mp.mpf(c) * vi
            residual = abs(comb)
            entry['pslq_residual'] = float(residual)
        else:
            entry['pslq_error'] = err if 'err' in locals() else 'no relation'
        results.append(entry)

    outp = Path(outpath)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(results, indent=2), encoding='utf-8')
    print('Wrote', outp)


if __name__ == '__main__':
    args = parse_args()
    run_targeted_pslq(top=args.top, precision=args.precision, n_terms=args.n_terms, outpath=args.out)
