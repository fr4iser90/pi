#!/usr/bin/env python3
"""
Attempt symbolic simplification for top PSLQ candidates using sympy.nsimplify.

Writes a JSON file with attempts and candidate metadata.
"""
import argparse
from pathlib import Path
import json, ast
import mpmath as mp
import phase2_investigation1_lis_pslq as pslq


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--top', type=int, default=20, help='top N candidates to try')
    p.add_argument('--precision', type=int, default=800, help='mp.dps precision')
    p.add_argument('--n_terms', type=int, default=20000, help='terms for series evaluation')
    p.add_argument('--out', type=str, default='results/symbolic_attempts.json')
    p.add_argument('--basis', type=str, default='', help='comma-separated basis names: pi,log2,log10,zeta3,EulerGamma,sqrt2')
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
        candidates.append({'ptype': ptype, 'params': list(tup), 'orig': e})
        if len(candidates) >= limit:
            break
    return candidates


def attempt_nsimplify(val_mpf, prec_digits=80):
    """Try a few nsimplify strategies; return dict of findings."""
    import sympy as sp

    s = mp.nstr(val_mpf, n=prec_digits)
    # Create sympy Float from decimal string
    try:
        symf = sp.N(s)
    except Exception:
        symf = sp.Float(str(val_mpf))

    findings = {}
    # 1) try rational multiple of pi: r = val/pi approx
    try:
        r = val_mpf / mp.pi
        r_s = mp.nstr(r, n=prec_digits)
        sr = sp.N(r_s)
        approx_r = sp.nsimplify(sr, [])
        findings['ratio_candidate'] = str(approx_r)
        findings['ratio_expr'] = f"({approx_r})*pi"
        # compute residual
        expr_val = float(sp.N(approx_r * sp.pi, prec_digits))
        findings['residual_ratio'] = abs(float(val_mpf) - expr_val)
    except Exception as e:
        findings['ratio_error'] = str(e)

    # 2) try nsimplify with user-specified basis (if any), otherwise fall back to pi and small logs
    try:
        # allow caller to pass 'basis_exprs' via closure variable if set
        basis_exprs = attempt_nsimplify._basis_exprs if hasattr(attempt_nsimplify, '_basis_exprs') else [sp.pi]
        expr = sp.nsimplify(symf, basis_exprs)
        findings['nsimplify_basis'] = str(expr)
        expr_val = float(sp.N(expr, prec_digits))
        findings['residual_nsimplify_basis'] = abs(float(val_mpf) - expr_val)
    except Exception as e:
        findings['nsimplify_basis_error'] = str(e)

    return findings


def make_basis_exprs(basis_str):
    """Parse comma-separated basis names into sympy expressions."""
    import sympy as sp
    if not basis_str:
        return []
    parts = [b.strip() for b in basis_str.split(',') if b.strip()]
    exprs = []
    for p in parts:
        lp = p.lower()
        if lp == 'pi':
            exprs.append(sp.pi)
        elif lp in ('log2', 'ln2'):
            exprs.append(sp.log(2))
        elif lp in ('log10', 'ln10'):
            exprs.append(sp.log(10))
        elif lp == 'zeta3':
            exprs.append(sp.zeta(3))
        elif lp in ('eulergamma', 'gamma'):
            exprs.append(sp.EulerGamma)
        elif lp.startswith('sqrt'):
            # allow sqrt2 or sqrt(3)
            try:
                if lp == 'sqrt2':
                    exprs.append(sp.sqrt(2))
                elif lp.startswith('sqrt(') and lp.endswith(')'):
                    n = lp[5:-1]
                    exprs.append(sp.sqrt(sp.Integer(int(n))))
            except Exception:
                continue
        else:
            # unknown token: try to eval as sympy expression
            try:
                exprs.append(sp.sympify(p))
            except Exception:
                continue
    return exprs


def main():
    args = parse_args()
    mp.dps = max(50, int(args.precision))
    # prepare basis expressions for nsimplify if requested
    basis_exprs = make_basis_exprs(args.basis)
    # attach to attempt_nsimplify so it can access inside its scope
    if basis_exprs:
        attempt_nsimplify._basis_exprs = basis_exprs
    candidates = load_top_candidates(args.top)
    out = []
    for i, cand in enumerate(candidates):
        ptype = cand['ptype']
        params = tuple(cand['params'])
        struct = make_structure(ptype)
        print(f"[{i}] evaluating candidate ptype={ptype} params={params}")
        try:
            val = pslq.series_evaluate(struct, params, n_terms=args.n_terms, prec=args.precision + 200)
            rel_err = None
            try:
                mp.dps = max(50, int(args.precision))
                rel_err = float(abs(val - mp.pi) / abs(mp.pi))
            except Exception:
                rel_err = None
            findings = attempt_nsimplify(val, prec_digits=args.precision)
            out.append({'index': i, 'ptype': ptype, 'params': params, 'rel_error': rel_err, 'findings': findings})
        except Exception as e:
            out.append({'index': i, 'ptype': ptype, 'params': params, 'error': str(e)})

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    with open(outp, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2)
    print('Wrote', outp)


if __name__ == '__main__':
    main()
