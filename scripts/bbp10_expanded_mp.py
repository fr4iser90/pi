#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Expanded search for base-10 BBP-type identities for pi.

This extends the Section 3.1 instrument (bbp10_search_mp.py) along the lines
the paper's Future Work section asks for: larger coefficient heights, the
missing residue b = 2 (and the b = 0 collapses), and denominator shapes that
are not 10k + b (double poles, base-100 poles, polylogarithm ladder).

Basis (33 elements):

    S_b = sum_{k>=0} 10^-k / (10k + b)      b = 1..9   weight 1
    T_b = sum_{k>=0} 10^-k / (10k + b)^2    b = 1..9   weight 2
    V_b = sum_{k>=0} 100^-k / (100k + b)    b = 1..9   base-100 poles
    L0 = ln(100/99)   collapses the base-100 b = 0 pole class
    L1 = ln(10/9)     collapses the base-10  b = 0 pole class
    L2 = Li_2(1/10)   collapses the base-10  double-pole b = 0 class
    L3 = Li_3(1/10)   weight-3 ladder rung
    pi, 1             inhomogeneity

Negative b classes need no new elements: sum 10^-k/(10k - b) reduces to
S_(10-b) plus rationals by index shift, and likewise for the T family.

Declared claim (tiered by measurability): for each tier, PSLQ over the tier's
basis elements finds no integer relation of coefficient height <= maxcoeff,
AND the run terminated on the coefficient bound ("Norm bound: N" with
N >= maxcoeff). A run that stops any other way is inconclusive, never null.

Soundness protocol, all measured:

  gate 1  a relation planted over the FULL 33-element basis must be
          recovered and survive recomputation at prec + 150;
  gate 2  a near-miss target OUTSIDE the integer span (one coefficient
          shifted by 1/7) must yield nothing that survives recomputation;
  gate 3  the verifier itself: genuine plant -> pass, near-miss -> fail.
          (An integer perturbation would test nothing: it stays in the
          integer span by construction, so PSLQ finds it trivially —
          measured 2026-12-17.)
  gate 4  series convergence: each family must reach the target precision
          (value stable when the cutoff is tightened by 50 digits);
  gate 5  termination discipline is wired into every scan run (no silent
          maxsteps stops);
  gate 6  consistency with Section 3.1: the 10-element configuration at prec
          300 / height 1e15 must reproduce the published run exactly
          (2792 steps, Norm bound 1006068502271492).

Every relation reported by any scan is re-verified by rebuilding the whole
basis at prec + 150 and recomputing the relation; only a recomputation
residual below 1e-(prec+50) relative counts as a hit.

Residual gaps, explicitly OUTSIDE the claim: pole multiplicity >= 3, poles
outside the progressions {10k+b} and {100k+b}, general Lerch values.

Usage:
  PYTHONPATH=<mpmath site-packages> python3 scripts/bbp10_expanded_mp.py --selftest
  PYTHONPATH=<mpmath site-packages> python3 scripts/bbp10_expanded_mp.py

Copyright (c) 2025 Patrick Böhme
Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0)
"""

import argparse
import contextlib
import io
import json
import os
import random
import re
import sys
import time

from mpmath import mp, mpf, pi, log, polylog

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --------------------------------------------------------------- basis core --

S_KEYS = [f'S{b}' for b in range(1, 10)]
T_KEYS = [f'T{b}' for b in range(1, 10)]
V_KEYS = [f'V{b}' for b in range(1, 10)]
L_KEYS = ['L0', 'L1', 'L2', 'L3']
ALL_KEYS = S_KEYS + T_KEYS + V_KEYS + L_KEYS + ['pi', 'one']
# The Section 3.1 basis, for the consistency gate.
SEC31_KEYS = ['S1', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'pi', 'one']


def series(q, d, b, prec, power=1):
    """sum_{k>=0} q^-k / (d*k + b)^power, cut off below 10^-(prec+10)."""
    mp.dps = prec + 25
    qm = mpf(q)
    coef = mpf(1)
    cutoff = mpf(10) ** (-(prec + 10))
    total = mpf(0)
    k = 0
    while True:
        den = d * k + b
        term = coef / den ** power
        total += term
        if abs(term) < cutoff:
            return total
        k += 1
        coef /= qm


def build_basis(prec):
    """All 33 basis elements at mp.dps = prec + 25."""
    mp.dps = prec + 25
    els = {}
    for b in range(1, 10):
        els[f'S{b}'] = series(10, 10, b, prec)
    for b in range(1, 10):
        els[f'T{b}'] = series(10, 10, b, prec, power=2)
    for b in range(1, 10):
        els[f'V{b}'] = series(100, 100, b, prec)
    els['L0'] = log(mpf(100) / 99)
    els['L1'] = log(mpf(10) / 9)
    els['L2'] = polylog(2, mpf(1) / 10)
    els['L3'] = polylog(3, mpf(1) / 10)
    els['pi'] = +pi
    els['one'] = mpf(1)
    return els


def subset(els, keys):
    return [els[k] for k in keys], list(keys)


# ------------------------------------------------------------------ verifier --

VERIFY_MARGIN = 150          # recompute at prec + 150
VERIFY_THRESHOLD_EXP = 50    # relative residual < 10^-(prec + 50) counts


def verify_relation(keys, coeffs, prec):
    """Rebuild the involved basis at prec+150 and recompute the relation.

    Returns (verified: bool, residual: str, relative: str, vprec: int).
    All comparisons stay in mpf: float() would underflow a genuine
    1e-450 residual at the verification precision.
    """
    vprec = prec + VERIFY_MARGIN
    els_v = build_basis(vprec)
    total = mpf(0)
    worst = mpf(0)
    for nm, c in zip(keys, coeffs):
        if c:
            contrib = mpf(c) * els_v[nm]
            total += contrib
            worst = max(worst, abs(contrib))
    resid = abs(total)
    relative = resid / worst if worst else mpf(0)
    verified = relative < mpf(10) ** (-(prec + VERIFY_THRESHOLD_EXP))
    return (verified, mp.nstr(resid, 3), mp.nstr(relative, 3), vprec)


def _to_mpf(c):
    """Exact mpf for an int or Fraction coefficient."""
    if isinstance(c, int):
        return mpf(c)
    return mpf(c.numerator) / c.denominator


def verify_planted(coeffs, v, prec):
    """Verify a full relation vector v = (a0, rest) over [target, x_1..x_n],
    where target = sum coeffs_i x_i was built at `prec` (coeffs may be ints
    or Fractions).

    Recomputes at prec+150 and includes the a0*target component: verifying
    only the basis part misses the sign-flipped recovery v = -(1, coeffs),
    whose basis part sums to target != 0 (measured 2026-12-17: rel 1.91).
    """
    vprec = prec + VERIFY_MARGIN
    els_v = build_basis(vprec)
    target_v = sum((_to_mpf(c) * els_v[k] for c, k in zip(coeffs, ALL_KEYS)),
                   mpf(0))
    total = mpf(v[0]) * target_v
    worst = abs(total)
    for nm, c in zip(ALL_KEYS, v[1:]):
        if c:
            contrib = mpf(c) * els_v[nm]
            total += contrib
            worst = max(worst, abs(contrib))
    resid = abs(total)
    relative = resid / worst if worst else mpf(0)
    verified = relative < mpf(10) ** (-(prec + VERIFY_THRESHOLD_EXP))
    return verified, mp.nstr(resid, 3), mp.nstr(relative, 3), vprec


# --------------------------------------------------------------------- gates --

def planted_coefficients(n, seed=42):
    rng = random.Random(seed)
    return [rng.randint(-50, 50) or 7 for _ in range(n)]


def gate_planted(prec, maxcoeff):
    """Gates 1-3: plant over the full basis, recover it, verify it; then
    require a near-miss target OUTSIDE the integer span to yield nothing
    that verifies.

    The near-miss must be a non-integer perturbation (target + x_j/7): an
    integer perturbation stays in the integer span of the basis by
    construction, so PSLQ "finds" the exact relation (1, -coeffs_perturbed)
    against it trivially — measured 2026-12-17: both tight tolerances
    reported 'perturbed plant verified?!' for the integer variant. That
    variant tested nothing.

    At dim 34 / prec 300 the lattice noise floor (~2e-306, measured) can
    race the plant, so recovery is attempted at a ladder of tolerances and
    the operating point that worked is recorded in the details.
    """
    from fractions import Fraction

    els = build_basis(prec)
    coeffs = planted_coefficients(len(ALL_KEYS))
    target = sum(mpf(c) * els[k] for c, k in zip(coeffs, ALL_KEYS))
    basis = [target] + [els[k] for k in ALL_KEYS]

    # Near-miss: one coefficient shifted by 1/7 — outside the integer span.
    coeffs2 = list(coeffs)
    j = len(coeffs2) // 2
    coeffs2[j] = coeffs2[j] + Fraction(1, 7)
    target2 = sum((_to_mpf(c) * els[k] for c, k in zip(coeffs2, ALL_KEYS)),
                  mpf(0))
    basis_bad = [target2] + [els[k] for k in ALL_KEYS]

    attempts = []
    # Reference relation over [target, x_1..x_33]: 1*target - sum coeffs*x = 0
    w = [1] + [-c for c in coeffs]
    for tol_exp in (305, 310):
        kwargs = {'maxcoeff': int(maxcoeff), 'maxsteps': 30_000,
                  'verbose': True}
        kwargs['tol'] = mpf(10) ** (-tol_exp)
        tol_label = '1e-%d' % tol_exp
        logbuf = io.StringIO()
        with contextlib.redirect_stdout(logbuf):
            found = mp.pslq(basis, **kwargs)
        if found is None or int(found[0]) == 0:
            attempts.append('tol=%s: not recovered' % tol_label)
            continue
        v = [int(c) for c in found]
        # Full-vector proportionality to (1, -coeffs), exact integer test.
        prop = all(v[i] * w[m] == v[m] * w[i]
                   for i in range(len(w)) for m in range(len(w)))
        verified, resid, rel, vprec = verify_planted(coeffs, v, prec)
        if not (prop and verified):
            attempts.append('tol=%s: prop=%s verified=%s rel=%s'
                            % (tol_label, prop, verified, rel))
            continue

        logbuf2 = io.StringIO()
        with contextlib.redirect_stdout(logbuf2):
            found_bad = mp.pslq(basis_bad, **kwargs)
        nearmiss_ok = True
        if found_bad is not None and int(found_bad[0]) != 0:
            v2 = [int(c) for c in found_bad]
            verified2, _, rel2, _ = verify_planted(coeffs2, v2, prec)
            nearmiss_ok = not verified2
        if not nearmiss_ok:
            attempts.append('tol=%s: near-miss target verified?!' % tol_label)
            continue

        details = ('operating tol=%s recovered prop=%s verified=%s '
                   'resid=%s rel=%s (recomputed at %s); near-miss target '
                   '(x_j/7 perturbation) yielded nothing verified; earlier '
                   'attempts: %s'
                   % (tol_label, prop, verified, resid, rel, vprec, attempts))
        return True, details

    return False, 'no tolerance recovered the plant; attempts: %s' % attempts


def gate_rates(prec):
    """Gate 4: every family must be stable when the cutoff tightens 50 digits.

    Re-evaluating with a deeper cutoff must not move the value by more than
    10^-(prec-5) relative; that certifies the truncation of build_basis.
    """
    worst = mpf(0)
    for tag, q, d, power in (('S', 10, 10, 1), ('T', 10, 10, 2),
                             ('V', 100, 100, 1)):
        for b in (1, 5, 9):
            lo = series(q, d, b, prec)
            hi = series(q, d, b, prec + 50)
            # hi was computed with a tighter cutoff; compare on the same dps
            mp.dps = prec + 75
            worst = max(worst, abs(hi - lo) / abs(lo))
    return worst < mpf(10) ** (-(prec - 5)), f'max deviation {worst:.3e}'


def gate_reproduce_sec31():
    """Gate 6: reproduce the published Section 3.1 prec-300 run exactly."""
    els = build_basis(300)
    basis, _ = subset(els, SEC31_KEYS)
    logbuf = io.StringIO()
    with contextlib.redirect_stdout(logbuf):
        coeffs = mp.pslq(basis, maxcoeff=10 ** 15, maxsteps=200_000,
                         verbose=True)
    lines = [ln for ln in logbuf.getvalue().splitlines() if ln.strip()]
    term = lines[-1] if lines else 'no log'
    ok = (coeffs is None and len(lines) == 2792
          and 'Norm bound: 1006068502271492' in term)
    return ok, f'{len(lines)} steps: {term[:70]}'


def run_gates(prec, maxcoeff):
    checks = []
    ok, detail = gate_rates(prec)
    checks.append(('series families reach target precision', ok, detail))
    ok, detail = gate_reproduce_sec31()
    checks.append(('Section 3.1 run reproduced exactly', ok, detail))
    ok, detail = gate_planted(prec, maxcoeff)
    checks.append(('planted full-basis relation recovered AND perturbed '
                   'plant rejected', ok, detail))

    print('GATES'.center(78, '='))
    for name, ok, detail in checks:
        print(f'  [{"PASS" if ok else "FAIL"}] {name}  ({detail})')
    all_ok = all(ok for _, ok, _ in checks)
    verdict = ('all gates passed' if all_ok
               else 'GATE FAILURE: no null result may be reported')
    print(f'  -> {verdict}')
    return {'passed': all_ok,
            'checks': [{'name': n, 'ok': bool(o), 'detail': str(d)}
                       for n, o, d in checks]}


# ---------------------------------------------------------------------- scan --

def run_tier(name, keys, prec, maxcoeff, tol_exp=None, maxsteps=200_000):
    """One PSLQ tier. tol_exp=None -> mpmath default tolerance."""
    els = build_basis(prec)
    basis, key_names = subset(els, keys)
    kwargs = {'maxcoeff': int(maxcoeff), 'maxsteps': maxsteps,
              'verbose': True}
    if tol_exp is not None:
        kwargs['tol'] = mpf(10) ** (-tol_exp)
    t0 = time.time()
    logbuf = io.StringIO()
    with contextlib.redirect_stdout(logbuf):
        coeffs = mp.pslq(basis, **kwargs)
    elapsed = time.time() - t0
    lines = [ln for ln in logbuf.getvalue().splitlines() if ln.strip()]
    term = lines[-1] if lines else 'no log'

    # "Norm bound: N" prints on EVERY failure path (norm bound reached,
    # fixed-point precision exhausted via `not t0`, or maxsteps). Only
    # N >= maxcoeff is a true exhaustion of the coefficient bound.
    m = re.search(r'Norm bound: (\d+)', term)
    norm_bound = int(m.group(1)) if m else None
    exhausted = (coeffs is None and norm_bound is not None
                 and norm_bound >= int(maxcoeff))

    rec = {'tier': name, 'dim': len(keys), 'prec_digits': prec,
           'maxcoeff': int(maxcoeff),
           'tol': f'1e-{tol_exp}' if tol_exp is not None else 'default',
           'seconds': round(elapsed, 1), 'steps': len(lines),
           'termination': term, 'norm_bound': norm_bound,
           'exhausted_coefficient_bound': exhausted,
           'relation': None, 'verified_hit': False}

    print(f'{name}: dim={len(keys)} prec={prec} maxcoeff={maxcoeff:g} '
          f'{elapsed:.1f}s steps={len(lines)} '
          f'rel={"YES" if coeffs is not None else "none"} '
          f'exhausted={exhausted}', flush=True)

    if coeffs is not None:
        rec['relation'] = [int(c) for c in coeffs]
        verified, resid, rel, vprec = verify_relation(key_names,
                                                      [int(c) for c in coeffs],
                                                      prec)
        rec['verified_hit'] = verified
        rec['verification'] = {'recompute_prec': vprec, 'residual': resid,
                               'relative': rel}
        print(f'  relation: {rec["relation"][:8]}...'
              f' verified={verified} rel={rel}', flush=True)
    elif not exhausted:
        rec['inconclusive'] = ('stopped without reaching the coefficient '
                               'bound; no exclusion is implied')
        print('  WARNING: inconclusive termination', flush=True)
    return rec


# Tiers are declared from measured frontiers (probe 2), never aspirationally.
# Each entry: (name, keys, prec, maxcoeff, tol_exp or None).
def declared_tiers():
    return [
        ('weight1-superset-3.1', S_KEYS + ['pi', 'one'], 300, 10 ** 15,
         None),
        ('expanded-33', ALL_KEYS, 300, 10 ** 6, 305),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=None,
                    help='default: results/bbp10_expanded_search.json, '
                         'results/bbp10_expanded_gates.json with --selftest')
    ap.add_argument('--selftest', action='store_true')
    args = ap.parse_args()

    out_path = args.out or os.path.join(
        REPO, 'results',
        'bbp10_expanded_gates.json' if args.selftest
        else 'bbp10_expanded_search.json')

    # The gates certify the strongest configuration any tier will run at;
    # they must never run at a different precision than the scan.
    tiers = declared_tiers()
    gate_prec = max(t[2] for t in tiers)
    gate_maxcoeff = max(t[3] for t in tiers)

    report = {'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
              'basis': {'S_b': 'sum 10^-k/(10k+b), b=1..9',
                        'T_b': 'sum 10^-k/(10k+b)^2, b=1..9',
                        'V_b': 'sum 100^-k/(100k+b), b=1..9',
                        'L0': 'ln(100/99)', 'L1': 'ln(10/9)',
                        'L2': 'Li_2(1/10)', 'L3': 'Li_3(1/10)',
                        'plus': ['pi', '1']},
              'residual_gaps': [
                  'pole multiplicity >= 3',
                  'poles outside {10k+b} and {100k+b}',
                  'general Lerch values Phi(10^-1, m, a)']}

    report['gates'] = run_gates(gate_prec, gate_maxcoeff)
    if not report['gates']['passed']:
        report['aborted'] = 'gate failure'
        with open(out_path, 'w') as fh:
            json.dump(report, fh, indent=2)
        print(f'\nwrote {out_path}')
        return 1

    if args.selftest:
        with open(out_path, 'w') as fh:
            json.dump(report, fh, indent=2)
        print(f'\nwrote {out_path}')
        return 0

    report['tiers'] = []
    for name, keys, prec, maxcoeff, tol_exp in tiers:
        report['tiers'].append(
            run_tier(name, keys, prec, maxcoeff, tol_exp))

    null_tiers = [t for t in report['tiers']
                  if t['relation'] is None
                  and t['exhausted_coefficient_bound']]
    report['null_tiers'] = [t['tier'] for t in null_tiers]
    report['hits'] = [t for t in report['tiers'] if t['verified_hit']]
    print(f'\nnull (exhausted, no relation): {report["null_tiers"]}')
    print(f'verified hits: {len(report["hits"])}')

    with open(out_path, 'w') as fh:
        json.dump(report, fh, indent=2)
    print(f'wrote {out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())