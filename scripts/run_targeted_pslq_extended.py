#!/usr/bin/env python3
"""Run targeted PSLQ for top candidates with an extendable basis.

Usage example:
  python scripts/run_targeted_pslq_extended.py --top 3 --precision 3000 \
      --n_terms 20000 --basis pi,pi2,log2,log3,zeta3,zeta5,EulerGamma,sqrt2 --out results/pslq_targeted_top3_extended.json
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
    p.add_argument('--basis', type=str, default='pi,pi2,log2,log3,zeta3,zeta5,EulerGamma,sqrt2',
                   help='comma-separated basis tokens')
    p.add_argument('--out', type=str, default='results/pslq_targeted_topN_extended.json')
    return p.parse_args()


def basis_token_to_mp(tok):
    t = tok.strip().lower()
    if t == 'pi':
        return mp.pi
    if t == 'pi2' or t == 'pi^2' or t == 'pi**2':
        return mp.pi**2
    if t in ('log2', 'ln2'):
        return mp.log(2)
    if t in ('log3', 'ln3'):
        return mp.log(3)
    if t == 'zeta3':
        return mp.zeta(3)
    if t == 'zeta5':
        return mp.zeta(5)
    if t in ('eulergamma', 'gamma'):
        return mp.euler
    if t.startswith('sqrt'):
        # sqrt2 or sqrt(3)
        if t == 'sqrt2':
            return mp.sqrt(2)
        if t.startswith('sqrt(') and t.endswith(')'):
            try:
                n = int(t[5:-1])
                return mp.sqrt(n)
            except Exception:
                pass
    # try to evaluate as float constant
    try:
        return mp.mpf(tok)
    except Exception:
        return None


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


def run(top=3, precision=3000, n_terms=20000, basis_tokens='pi,pi2,log2,log3,zeta3,zeta5,EulerGamma,sqrt2', outpath='results/pslq_targeted_topN_extended.json'):
    mp.dps = max(50, precision)
    basis_list = [b.strip() for b in basis_tokens.split(',') if b.strip()]
    basis_vals = []
    for tok in basis_list:
        v = basis_token_to_mp(tok)
        if v is None:
            print(f"Warning: unknown basis token '{tok}' — skipping")
        else:
            basis_vals.append((tok, v))

    # ensure 1 is included
    if '1' not in [t for t, _ in basis_vals]:
        basis_vals.append(('1', mp.mpf(1)))

    candidates = load_top_candidates(top)
    results = []
    for i, cand in enumerate(candidates):
        ptype = cand['ptype']
        params = tuple(cand['params'])
        struct = make_structure(ptype)
        print(f"[{i}] evaluating candidate ptype={ptype} params={params}")
        val = pslq_mod.series_evaluate(struct, params, n_terms=n_terms, prec=precision + 200)
        mp.dps = precision
        # build vector v = [val] + basis_values
        vlist = [val] + [bv for _, bv in basis_vals]
        try:
            coeffs = mp.pslq(vlist, tol=None, maxcoeff=10**10, maxsteps=500)
        except Exception as e:
            coeffs = None
            err = str(e)

        entry = {'index': i, 'ptype': ptype, 'params': params, 'rel_error': float(abs(val-mp.pi)/abs(mp.pi)), 'basis': [t for t, _ in basis_vals], 'pslq_coeffs': coeffs}
        if coeffs is not None:
            comb = mp.mpf(0)
            for c, vi in zip(coeffs, vlist):
                comb += mp.mpf(c) * vi
            entry['pslq_residual'] = float(abs(comb))
        else:
            entry['pslq_error'] = err if 'err' in locals() else 'no relation'
        results.append(entry)

    outp = Path(outpath)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(results, indent=2), encoding='utf-8')
    print('Wrote', outp)


if __name__ == '__main__':
    args = parse_args()
    run(top=args.top, precision=args.precision, n_terms=args.n_terms, basis_tokens=args.basis, outpath=args.out)
