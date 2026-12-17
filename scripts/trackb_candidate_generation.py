#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Track B.2 step 3: candidate generation — PSLQ battery over the CM cube
ladder.

For each class-number-one (Heegner) discriminant d the singular modulus
j(tau_d) is a perfect cube (measured: results/trackb_cm_table.json, gates
all passing). The cube roots form a ladder c_d; the Chudnovsky series is the
canonical construction at the top rung, 640320^3 = -j(tau_-163). This
battery asks the structural Track-B question: do the OTHER rungs give
pi-identities of the Ramanujan/Chudnovsky type, or are they systematic
negatives?

Summand (Chudnovsky shape), with a_k = (6k)! / ((3k)! (k!)^3):

    w_k(c) = (-1)^k * a_k * c^(-3k)
    S0(c)  = sum_k w_k(c)
    S1(c)  = sum_k k * w_k(c)

A Ramanujan-type identity has the form

    A*S0(c) + B*S1(c) = q * sqrt(dd) / pi        (A, B, q integers)

equivalently an integer relation among the 3-vector

    [S0(c)*pi,  S1(c)*pi,  sqrt(dd)].

Per the measured dimension trap (scripts/series_search_mp.py: a stacked
multi-sqrt vector lets lattice noise beat the default tolerance and fabricate
a spurious relation), EVERY rung is tested with its OWN 3-vector PSLQ — never
a stacked vector. tol is placed between the two measured bands
(10^-(prec+5)); maxsteps is generous; the termination is judged only by the
parsed "Norm bound: N" (N >= maxcoeff is the only sound exhaustion).

Declared squarefree helper per rung: dd = squarefree part of c (c divided by
its largest square divisor). This is the Chudnovsky choice — c = 640320 =
2^6 * 10005 and sqrt(640320) = 8*sqrt(10005), so the known identity carries
sqrt(10005) — and it is a DECLARED restriction: other squarefree helpers are
outside the claim (residual gap, documented not hidden).

Convergence. The summand grows like 1728^k (Stirling: 6^6/3^3 = 1728), so a
rung converges iff c^3 > 1728, i.e. c > 12, at an asymptotic rate
log10(c^3 / 1728) digits per term. The cube ladder is therefore a
convergence-rate ladder:

    c=15: 0.29   c=20: 0.66   c=32: 1.28   c=96: 2.71
    c=960: 5.71  c=5280: 7.93 c=640320: 14.18  digits/term

c=12 (d=1) is the divergence boundary (rate 0) and is excluded; d=3 has
j=0 and no cube root.

Gates (all measured, repo style — a null may not be reported unless the
mechanism is certified at the operating point):

  G1 summand self-test: the a_k recurrence reproduces the exact factorial
     values (6k)!/((3k)!(k!)^3) for k = 0..10.
  G2 Chudnovsky control (positive): at c = 640320 the 3-vector PSLQ must
     recover the known relation
         13591409*S0*pi + 545140134*S1*pi - 426880*sqrt(10005) = 0
     (up to sign/scale) AND it must verify by recomputation at prec+150.
     The known best must register as a hit.
  G3 convergence: each S0(c), S1(c) is stable when the cutoff tightens 50
     digits (certifies the truncation of moment_series).
  G4 negative control: perturbing the recovered Chudnovsky relation by +1 on
     one coefficient must be REJECTED by the verifier (it is not a relation).

Null discipline: a rung is a null only on "Norm bound: N" exhaustion with
N >= maxcoeff. Every reported relation is re-verified by rebuilding the two
moment series at prec+150 and recomputing the full relation vector; a
relative residual below 10^-(prec+50) is the only accepted hit.

Residual gaps, explicitly OUTSIDE the claim: squarefree helpers dd other
than the squarefree part of c; summand shapes other than the Chudnovsky
(6k)!/((3k)!(k!)^3) form (e.g. the level-2 / cubic Borwein families); any
base-10 mapping of the CM data (the ultimate Track-B target, still open).

Usage:
  PYTHONPATH=<mpmath site-packages> python3 scripts/trackb_candidate_generation.py --selftest
  PYTHONPATH=<mpmath site-packages> python3 scripts/trackb_candidate_generation.py

Copyright (c) 2025 Patrick Böhme
Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0)
"""

import argparse
import contextlib
import io
import json
import math
import os
import re
import sys
import time

from mpmath import mp, mpf, pi, sqrt

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Operating point (matches the Section 3.1 / T1-T2 tiers).
PREC = 300
MAXCOEFF = 10 ** 15
TOL_EXP = PREC + 5          # between the real-relation floor and 3D noise
MAXSTEPS = 200_000
VERIFY_MARGIN = 150         # recompute relations at prec + 150
VERIFY_THRESHOLD_EXP = 50   # relative residual < 10^-(prec+50) counts
MAX_K = 50_000              # safety guard on the series cutoff loop

# (d, discriminant, c) with c = |cube root of j(tau_d)|, convergent rungs
# (c^3 > 1728) only. Source: results/trackb_cm_table.json (gates passing).
# c=12 (d=1) is the divergence boundary and d=3 has j=0 — both excluded.
CUBE_LADDER = [
    (7,   -7,   15),
    (2,   -8,   20),
    (11,  -11,  32),
    (19,  -19,  96),
    (43,  -43,  960),
    (67,  -67,  5280),
    (163, -163, 640320),
]
DIVERGENCE_BOUNDARY = {'d': 1, 'disc': -4, 'c': 12, 'rate': 0.0}

CHUDNOVSKY_C = 640320
CHUDNOVSKY_DD = 10005
# 13591409*S0*pi + 545140134*S1*pi - 426880*sqrt(10005) = 0
CHUDNOVSKY_REL = (13591409, 545140134, -426880)


# ------------------------------------------------------------------ ladder ---

def squarefree_part(c):
    """Squarefree part of the integer c: product of the primes with an odd
    exponent (c divided by its largest square divisor). Chudnovsky check:
    squarefree_part(640320) == 10005."""
    n = c
    d = 1
    p = 2
    while p * p <= n:
        e = 0
        while n % p == 0:
            n //= p
            e += 1
        if e % 2 == 1:
            d *= p
        p += 1
    if n > 1:
        d *= n
    return d


def convergence_rate(c):
    """Asymptotic digits per term: log10(c^3 / 1728)."""
    return math.log10(c ** 3 / 1728.0)


def moment_series(c, prec):
    """S0 = sum_k (-1)^k a_k c^-3k and S1 = sum_k k (-1)^k a_k c^-3k at
    mp.dps = prec+25, cut off below 10^-(prec+10). The summand ratio is the
    exact integer recurrence

        a_k / a_{k-1} = (6k)(6k-1)...(6k-5) / ((3k)(3k-1)(3k-2) k^3),

    so t_k = t_{k-1} * (-1) * a_k/a_{k-1} / c^3 with t_0 = 1.

    Returns (S0, S1, k_used, converged)."""
    mp.dps = prec + 25
    c3 = c ** 3                      # exact integer
    cutoff = mpf(10) ** (-(prec + 10))
    S0 = mpf(1)                      # t_0 = 1
    S1 = mpf(0)
    t = mpf(1)
    k = 1
    while k <= MAX_K:
        num = 1
        for i in range(6):
            num *= (6 * k - i)
        den = (3 * k) * (3 * k - 1) * (3 * k - 2) * (k ** 3) * c3
        t = t * mpf(-num) / mpf(den)
        S0 += t
        S1 += k * t
        if abs(t) < cutoff:
            return S0, S1, k, True
        k += 1
    return S0, S1, k, False


# ----------------------------------------------------------------- verifier --

def verify_rung(c, coeffs, prec):
    """Rebuild the two moment series at prec+150 and recompute the relation
    coeffs . [S0*pi, S1*pi, sqrt(dd)] = 0. Returns (verified, resid, rel,
    vprec). All comparisons stay in mpf."""
    dd = squarefree_part(c)
    vprec = prec + VERIFY_MARGIN
    S0, S1, _, conv = moment_series(c, vprec)
    if not conv:
        return False, 'series did not converge at vprec', 'nan', vprec
    x0 = S0 * pi
    x1 = S1 * pi
    x2 = sqrt(mpf(dd))
    terms = [mpf(coeffs[0]) * x0, mpf(coeffs[1]) * x1, mpf(coeffs[2]) * x2]
    total = terms[0] + terms[1] + terms[2]
    worst = max(abs(terms[0]), abs(terms[1]), abs(terms[2]))
    resid = abs(total)
    relative = resid / worst if worst else mpf(0)
    verified = relative < mpf(10) ** (-(prec + VERIFY_THRESHOLD_EXP))
    return verified, mp.nstr(resid, 3), mp.nstr(relative, 3), vprec


# -------------------------------------------------------------------- scan ---

def rung_pslq(c, prec, maxcoeff, maxsteps=MAXSTEPS):
    """One 3-vector PSLQ for a single rung. Returns a record dict."""
    dd = squarefree_part(c)
    rate = convergence_rate(c)
    S0, S1, k_used, conv = moment_series(c, prec)
    basis = [S0 * pi, S1 * pi, sqrt(mpf(dd))]
    kwargs = {'maxcoeff': int(maxcoeff), 'maxsteps': maxsteps,
              'verbose': True, 'tol': mpf(10) ** (-(prec + 5))}
    t0 = time.time()
    logbuf = io.StringIO()
    with contextlib.redirect_stdout(logbuf):
        coeffs = mp.pslq(basis, **kwargs)
    elapsed = time.time() - t0
    lines = [ln for ln in logbuf.getvalue().splitlines() if ln.strip()]
    term = lines[-1] if lines else 'no log'

    # "Norm bound: N" prints on EVERY failure path; only N >= maxcoeff is a
    # true exhaustion of the coefficient bound.
    m = re.search(r'Norm bound: (\d+)', term)
    norm_bound = int(m.group(1)) if m else None
    exhausted = (coeffs is None and norm_bound is not None
                 and norm_bound >= int(maxcoeff))

    rec = {'d': None, 'c': c, 'dd': dd, 'rate_digits_per_term': round(rate, 4),
           'converged': conv, 'series_terms': k_used,
           'dim': 3, 'prec_digits': prec, 'maxcoeff': int(maxcoeff),
           'tol': '1e-%d' % (prec + 5), 'seconds': round(elapsed, 2),
           'steps': len(lines), 'termination': term,
           'norm_bound': norm_bound,
           'exhausted_coefficient_bound': exhausted,
           'relation': None, 'verified_hit': False}

    if coeffs is not None:
        rec['relation'] = [int(x) for x in coeffs]
        verified, resid, rel, vprec = verify_rung(c, rec['relation'], prec)
        rec['verified_hit'] = verified
        rec['verification'] = {'recompute_prec': vprec, 'residual': resid,
                               'relative': rel}
    elif not exhausted:
        rec['inconclusive'] = ('stopped without reaching the coefficient '
                               'bound; no exclusion is implied')
    return rec


# -------------------------------------------------------------------- gates --

def gate_summand():
    """G1: the a_k recurrence reproduces the exact factorial values."""
    a = 1
    bad = []
    for k in range(0, 11):
        exact = (math.factorial(6 * k)
                 // (math.factorial(3 * k) * math.factorial(k) ** 3))
        if k > 0:
            num = 1
            for i in range(6):
                num *= (6 * k - i)
            den = (3 * k) * (3 * k - 1) * (3 * k - 2) * (k ** 3)
            a = a * num // den
        if a != exact:
            bad.append('k=%d recur=%d exact=%d' % (k, a, exact))
    ok = not bad
    detail = ('a_k matches (6k)!/((3k)!(k!)^3) for k=0..10'
              if ok else '; '.join(bad))
    # also pin the squarefree-part helper on the Chudnovsky value
    if squarefree_part(CHUDNOVSKY_C) != CHUDNOVSKY_DD:
        ok = False
        detail = 'squarefree_part(640320)=%d != %d' % (
            squarefree_part(CHUDNOVSKY_C), CHUDNOVSKY_DD)
    return ok, detail


def _proportional_to_chudnovsky(coeffs):
    """True if coeffs is an integer multiple (incl. sign) of CHUDNOVSKY_REL."""
    return all(coeffs[i] * CHUDNOVSKY_REL[m] == CHUDNOVSKY_REL[i] * coeffs[m]
               for i in range(3) for m in range(3))


def gate_chudnovsky(prec, maxcoeff):
    """G2 (positive control): the known Chudnovsky relation must register as
    a verified hit at c = 640320."""
    rec = rung_pslq(CHUDNOVSKY_C, prec, maxcoeff)
    if rec['relation'] is None:
        return False, ('Chudnovsky control found NO relation at c=%d '
                       '(steps=%s, term=%s)'
                       % (CHUDNOVSKY_C, rec['steps'], rec['termination'][:60]))
    prop = _proportional_to_chudnovsky(rec['relation'])
    ok = prop and rec['verified_hit']
    detail = ('relation=%s proportional_to_known=%s verified=%s rel=%s '
              '(steps=%s)' % (rec['relation'][:3], prop, rec['verified_hit'],
                              rec.get('verification', {}).get('relative', '?'),
                              rec['steps']))
    return ok, detail


def gate_convergence(prec):
    """G3: every rung's series is stable when the cutoff tightens 50 digits."""
    worst = mpf(0)
    for (_, _, c) in CUBE_LADDER:
        S0_lo, S1_lo, _, conv_lo = moment_series(c, prec)
        S0_hi, S1_hi, _, conv_hi = moment_series(c, prec + 50)
        if not (conv_lo and conv_hi):
            return False, 'rung c=%d did not converge' % c
        mp.dps = prec + 75
        for lo, hi in ((S0_lo, S0_hi), (S1_lo, S1_hi)):
            if lo != 0:
                worst = max(worst, abs(hi - lo) / abs(lo))
    ok = worst < mpf(10) ** (-(prec - 5))
    return ok, 'max relative deviation %.3e' % worst


def gate_negative_control(prec, maxcoeff):
    """G4: the verifier must REJECT a perturbed (non-)relation. Take the
    known Chudnovsky relation, bump one coefficient by +1, and require the
    prec+150 recomputation to fail."""
    perturbed = list(CHUDNOVSKY_REL)
    perturbed[2] += 1
    verified, resid, rel, vprec = verify_rung(CHUDNOVSKY_C, perturbed, prec)
    ok = not verified
    return ok, ('perturbed relation rel=%s verified=%s (recomputed at %s); '
                'verifier rejected it' % (rel, verified, vprec))


def run_gates(prec, maxcoeff):
    checks = []
    ok, detail = gate_summand()
    checks.append(('G1 summand recurrence + squarefree helper', ok, detail))
    ok, detail = gate_convergence(prec)
    checks.append(('G3 series converge (cutoff +50 digits)', ok, detail))
    ok, detail = gate_chudnovsky(prec, maxcoeff)
    checks.append(('G2 Chudnovsky control registers AND verifies', ok, detail))
    ok, detail = gate_negative_control(prec, maxcoeff)
    checks.append(('G4 verifier rejects a perturbed relation', ok, detail))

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


# -------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=None,
                    help='default: results/trackb_candidate_generation.json '
                         '(..._gates.json with --selftest)')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--prec', type=int, default=PREC)
    args = ap.parse_args()
    prec = args.prec

    out_path = args.out or os.path.join(
        REPO, 'results',
        'trackb_candidate_generation_gates.json' if args.selftest
        else 'trackb_candidate_generation.json')

    report = {
        'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'method': '3-vector PSLQ per CM cube-ladder rung on '
                  '[S0*pi, S1*pi, sqrt(dd)], dd = squarefree part of c; '
                  'summand (-1)^k (6k)!/((3k)!(k!)^3) c^-3k',
        'params': {'prec_digits': prec, 'maxcoeff': MAXCOEFF,
                   'tol': '1e-%d' % (prec + 5), 'maxsteps': MAXSTEPS,
                   'verify_margin': VERIFY_MARGIN},
        'divergence_boundary': DIVERGENCE_BOUNDARY,
        'residual_gaps': [
            'squarefree helpers dd other than the squarefree part of c',
            'summand shapes other than the Chudnovsky (6k)!/((3k)!(k!)^3) '
            'form (level-2 / cubic Borwein families)',
            'any base-10 mapping of the CM data (open Track-B target)'],
    }

    report['gates'] = run_gates(prec, MAXCOEFF)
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

    report['rungs'] = []
    for (d, disc, c) in CUBE_LADDER:
        rec = rung_pslq(c, prec, MAXCOEFF)
        rec['d'] = d
        rec['disc'] = disc
        report['rungs'].append(rec)
        print('d=%3d c=%7d dd=%5d rate=%5.2f steps=%5d rel=%s verified=%s '
              'exhausted=%s' % (d, c, rec['dd'], rec['rate_digits_per_term'],
                                rec['steps'],
                                'YES' if rec['relation'] else 'none',
                                rec['verified_hit'],
                                rec['exhausted_coefficient_bound']),
              flush=True)
        if rec['relation'] and rec['verified_hit']:
            print('    relation: %s' % rec['relation'], flush=True)

    report['null_rungs'] = [r['c'] for r in report['rungs']
                            if r['relation'] is None
                            and r['exhausted_coefficient_bound']]
    report['hits'] = [r for r in report['rungs'] if r['verified_hit']]
    print(f'\nnull (exhausted, no relation): {report["null_rungs"]}')
    print(f'verified hits: {len(report["hits"])}')

    with open(out_path, 'w') as fh:
        json.dump(report, fh, indent=2)
    print(f'wrote {out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())