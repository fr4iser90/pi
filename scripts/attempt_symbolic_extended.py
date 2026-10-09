#!/usr/bin/env python3
"""
Extended symbolic search for top PSLQ candidates.

Tries multiple basis sets (pi, logs, zeta, Catalan, sqrt, EulerGamma) with sympy.nsimplify
and records the best expressions and residuals.

Usage:
  python scripts/attempt_symbolic_extended.py --top 20 --precision 800 --n_terms 20000 --out results/symbolic_extended_top20.json

"""
from pathlib import Path
import json, ast
import argparse
import mpmath as mp
import phase2_investigation1_lis_pslq as pslq


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--top', type=int, default=20)
    p.add_argument('--precision', type=int, default=800)
    p.add_argument('--n_terms', type=int, default=20000)
    p.add_argument('--out', type=str, default='results/symbolic_extended_top20.json')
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
        candidates.append({'ptype': ptype, 'params': list(tup), 'orig': e})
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


def try_bases(val, prec_digits, basis_sets):
    import sympy as sp

    s = mp.nstr(val, n=prec_digits)
    try:
        symf = sp.N(s)
    except Exception:
        symf = sp.Float(str(val))

    best = None
    results = []
    for basis in basis_sets:
        try:
            expr = sp.nsimplify(symf, basis, maxsteps=200)
            expr_val = float(sp.N(expr, prec_digits))
            resid = abs(float(val) - expr_val)
            rec = {'basis': [str(b) for b in basis], 'expr': str(expr), 'residual': resid}
            results.append(rec)
            if best is None or resid < best['residual']:
                best = rec
        except Exception as e:
            results.append({'basis': [str(b) for b in basis], 'error': str(e)})
    return best, results


def main():
    args = parse_args()
    mp.dps = max(50, int(args.precision))
    candidates = load_top_candidates(args.top)

    import sympy as sp

    # Define basis sets to try (small -> larger). Expanded with more constants.
    basis_sets = [
        [sp.pi],
        [sp.pi, sp.log(2)],
        [sp.pi, sp.log(2), sp.log(10)],
        [sp.pi, sp.log(2), sp.log(3), sp.log(5)],
        [sp.pi, sp.E],
        [sp.pi, sp.log(2), sp.EulerGamma],
        [sp.pi, sp.zeta(2), sp.zeta(3)],
        [sp.pi, sp.zeta(2), sp.zeta(3), sp.zeta(5)],
        [sp.pi, sp.log(2), sp.EulerGamma, sp.zeta(2), sp.zeta(3)],
        [sp.pi, sp.sqrt(2), sp.sqrt(3), sp.sqrt(5)],
        [sp.pi, sp.log(2), sp.log(10), sp.EulerGamma, sp.zeta(2), sp.zeta(3), sp.zeta(5)],
    ]

    out = []
    for i, cand in enumerate(candidates):
        ptype = cand['ptype']
        params = tuple(cand['params'])
        struct = make_structure(ptype)
        print(f'[{i}] evaluating ptype={ptype} params={params}')
        try:
            val = pslq.series_evaluate(struct, params, n_terms=args.n_terms, prec=args.precision + 200)
            mp.dps = max(50, int(args.precision))
            rel_err = float(abs(val - mp.pi) / abs(mp.pi))
            best, results = try_bases(val, prec_digits=args.precision, basis_sets=basis_sets)
            out.append({'index': i, 'ptype': ptype, 'params': params, 'rel_error': rel_err, 'best': best, 'results': results})
        except Exception as e:
            out.append({'index': i, 'ptype': ptype, 'params': params, 'error': str(e)})

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    with open(outp, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2)
    print('Wrote', outp)


if __name__ == '__main__':
    main()
