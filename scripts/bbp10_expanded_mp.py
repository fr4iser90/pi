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
  gate 2  the verifier must REJECT the measured lattice-artifact species
          (negative control; ground truth measured: the artifact's residual
          is flat from dps 525 to 1200, so it is not a relation). Target-
          based perturbations are useless as negative controls: rational
          ones stay in the Q-span and are found exactly (measured), integer
          ones stay in the integer span;
  gate 3  series convergence: each family must reach the target precision
          (value stable when the cutoff is tightened by 50 digits);
  gate 4  termination discipline is wired into every scan run (the "Norm
          bound" line prints on EVERY failure path; only a parsed
          N >= maxcoeff counts as exhaustion);
  gate 5  consistency with Section 3.1: the 10-element configuration at
          prec 300 / height 1e15 must reproduce the published run exactly
          (2792 steps, Norm bound 1006068502271492).

The gate suite runs at every precision the scan uses: the full suite at the
lowest tier precision (prec 300, where the artifact species were measured),
and rates + planted recovery at every higher tier precision — a tier's null
claim needs detection certified at that tier's own precision (T5: prec 500).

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
    """Gate 1 (positive): plant a relation over the full 33-element basis,
    recover it, and verify it at prec+150.

    At dim 34 / prec 300 the lattice noise floor (~2e-306, measured) can
    race the plant, so recovery is attempted at a ladder of tolerances and
    the operating point that worked is recorded in the details. Measured
    recovery at step ~5k with error 7e-327 — far before the noise wall at
    ~19k steps.

    A target-based NEGATIVE control is deliberately not used here: any
    rational perturbation of small denominator stays in the Q-span of the
    basis and is found exactly (measured 2026-12-17: target + x_j/7 yields
    the exact integer relation (7, -7*coeffs2); an integer perturbation is
    trivially in the span). The negative control lives in
    gate_artifact_rejection instead, where ground truth is measured rather
    than conjectured.
    """
    els = build_basis(prec)
    coeffs = planted_coefficients(len(ALL_KEYS))
    target = sum(mpf(c) * els[k] for c, k in zip(coeffs, ALL_KEYS))
    basis = [target] + [els[k] for k in ALL_KEYS]

    attempts = []
    # Reference relation over [target, x_1..x_33]: 1*target - sum coeffs*x = 0
    w = [1] + [-c for c in coeffs]
    # Tolerance ladder tied to the operating precision: prec+5 matches the
    # scan tiers, prec+10 is the fallback. (At prec 300 the measured noise
    # floor ~2e-306 sits just above 1e-305, so the plant is recovered at
    # step ~5k, far before the wall at ~19k.)
    for tol_exp in (prec + 5, prec + 10):
        kwargs = {'maxcoeff': int(maxcoeff), 'maxsteps': 30_000,
                  'verbose': True, 'tol': mpf(10) ** (-tol_exp)}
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

        details = ('operating tol=%s recovered prop=%s verified=%s '
                   'resid=%s rel=%s (recomputed at %s); earlier attempts: %s'
                   % (tol_label, prop, verified, resid, rel, vprec, attempts))
        return True, details

    return False, 'no tolerance recovered the plant; attempts: %s' % attempts


def gate_artifact_rejection(prec, maxcoeff):
    """Gate 2 (negative control): the verifier must REJECT the measured
    lattice-artifact species.

    PSLQ over the pure 33-dim basis at DEFAULT tolerance stops on a lattice
    artifact (measured: dim 32 at step ~14.6k, error ~4e-245; the same
    species at higher precisions has flat residuals from dps 525 to 1200 —
    trend test 2026-12-17 — i.e. it is provably not a relation). If PSLQ
    returns anything here, verification must fail.
    """
    els = build_basis(prec)
    basis = [els[k] for k in ALL_KEYS]
    logbuf = io.StringIO()
    with contextlib.redirect_stdout(logbuf):
        found = mp.pslq(basis, maxcoeff=int(maxcoeff), maxsteps=40_000,
                        verbose=True)
    if found is None:
        return False, ('no artifact returned at default tol; the negative '
                       'control is inert — investigate before trusting it')
    verified, resid, rel, vprec = verify_relation(
        ALL_KEYS, [int(c) for c in found], prec)
    ok = not verified
    return ok, ('artifact rel=%s verified=%s (recomputed at %s); '
                'verifier rejected it' % (rel, verified, vprec))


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


def run_gates(prec, maxcoeff, with_sec31=True, with_artifact=True):
    checks = []
    ok, detail = gate_rates(prec)
    checks.append(('series families reach target precision', ok, detail))
    if with_sec31:
        ok, detail = gate_reproduce_sec31()
        checks.append(('Section 3.1 run reproduced exactly', ok, detail))
    ok, detail = gate_planted(prec, maxcoeff)
    checks.append(('planted full-basis relation recovered AND verified',
                   ok, detail))
    if with_artifact:
        ok, detail = gate_artifact_rejection(prec, maxcoeff)
        checks.append(('verifier rejects the measured artifact species '
                       '(negative control)', ok, detail))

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


# Tiers are declared from measured frontiers (probe ladder, 2026-12-17),
# never aspirationally. Each entry: (name, keys, prec, maxcoeff, tol_exp).
# At prec 300 the wall is measured: above the declared heights at dim >= 29,
# PSLQ stops on forced lattice artifacts (height ~1e13, all 33 slots,
# residual flat under recomputation dps 525->1200). The precision ladder
# walks through them: the artifact species resurfaces at prec 350/400/450
# with residual ~10^-(prec-2) (measured 3.277e-348 / 1.757e-398 /
# 3.247e-447, all flat under recomputation — artifacts, not relations), but
# prec 500 / tol 1e-505 exhausts the 1e15 bound (final scan: N ~= 1.008e15,
# 36564 steps, 751 s; probe: N ~= 1.053e15 / 36400 steps — both exhaust).
# T5 is the headline — full height over the full 33-element
# basis — and it subsumes T1-T4's exclusion at height 1e15: a relation over
# a subset basis is a full-basis relation with zero coefficients on the
# unused elements.
def declared_tiers():
    return [
        ('T1-weight1-superset-of-3.1', S_KEYS + ['pi', 'one'],
         300, 10 ** 15, 305),
        ('T2-weight1-plus-double-poles', S_KEYS + T_KEYS + ['pi', 'one'],
         300, 10 ** 15, 305),
        ('T3-plus-base100-poles', S_KEYS + T_KEYS + V_KEYS + ['pi', 'one'],
         300, 10 ** 9, 305),
        ('T4-full-33-with-polylogs', ALL_KEYS, 300, 10 ** 9, 305),
        ('T5-full-33-prec500-full-height', ALL_KEYS, 500, 10 ** 15, 505),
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

    # Gates certify the mechanism at every precision the scan uses: the
    # full suite (incl. the Section 3.1 reproduction and the artifact
    # negative control, both measured at prec 300) at the lowest tier
    # precision, and rates + planted recovery at each higher one — a
    # tier's null claim needs detection certified at its own precision
    # (T5 runs at prec 500).
    tiers = declared_tiers()
    tier_preps = sorted({t[2] for t in tiers})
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

    report['gates'] = {}
    for i, gprec in enumerate(tier_preps):
        report['gates']['prec%d' % gprec] = run_gates(
            gprec, gate_maxcoeff,
            with_sec31=(i == 0), with_artifact=(i == 0))
    if not all(g['passed'] for g in report['gates'].values()):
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