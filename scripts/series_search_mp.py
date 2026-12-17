#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Search for a pi series that converges faster than Chudnovsky.

Motivation (Path A of the algorithm hunt): the champion remains Chudnovsky
(1988) at 14.181647... digits/term. A faster-converging hypergeometric
identity would beat it outright. This runner searches a declared space of
such identities with the same discipline as the base-10 BBP search
(scripts/bbp10_search_mp.py): validated gates first, exact arithmetic,
logged PSLQ termination, and an explicit coverage statement.

Target identity shape
---------------------
    sum_{k>=0} (A + B*k) * w_k(D)  =  q * sqrt(d) / pi        (*)

with w_k a factorial-ratio term from one of two structural families:

    SB      w_k = sign^k * (6k)! / ((3k)! (k!)^3 D^{3k})   (Chudnovsky shape)
    SA(m)   w_k = sign^k * (mk)! / ((k!)^m D^{mk})         (Ramanujan shape)

Asymptotic convergence rates (digits/term, from Stirling):

    SB      rate(D)    = 3*log10(D) - log10(1728)
    SA(m)   rate(m, D) = m*log10(D/m)

Chudnovsky is SB at D = 640320 with rate 14.181647...; Ramanujan is SA(4)
at D = 396 with rate 7.98. Only D with rate strictly above the Chudnovsky
rate are declared scan candidates: a slower series cannot beat the champion
by construction, and saying so is part of the coverage statement.

Detector
--------
S_0 = sum w_k and S_1 = sum k*w_k are computed at prec+25 digits in exact
integer coefficient ratios. A genuine identity (*) has support in exactly one
d-slice:

    a*(S_0*pi) + b*(S_1*pi) + c*sqrt(d) = 0     with (A,B) = (a,b),

so each declared d is tested as its own 3-vector PSLQ (complete, and far less
noise-prone than one stacked PSLQ). helper_set(D) is the union of the
squarefree kernels of D/2^j, j = 0..v2(D), and a declared global set GLOBAL_D.
A returned relation is only counted as a hit after re-verification at
prec+150 digits (threshold 1e-100).

Declared space and its limits
-----------------------------
This is a bounded exclusion search, in the spirit of Section 3.1:
  - families SB (sign -1) and SA(m) (sign +1) only;
  - integer D above the rate threshold only;
  - sqrt(d) coefficients restricted to helper_set(D);
  - coefficient height <= --maxcoeff;
  - identities with k^2 or higher polynomial factors, or with non-hypergeometric
    w_k, are outside the declared space.
A null result rules out exactly the declared space and nothing more.

Gates (all must pass before any null result may be reported)
------------------------------------------------------------
  G1  the Chudnovsky identity (SB, D=640320) must be recovered through the
      exact detector code path used on the scan
  G2  the Ramanujan identity (SA(4), D=396) must likewise be recovered
  G3  a perturbed parameter (SB, D=640321) must NOT register
  G4  PSLQ must recover an integer relation planted by construction
  G5  the truncation tail must sit below 1e-(prec+5), verified against a
      50-digit-deeper recomputation
  G6  the asymptotic rate formula must match the exact term ratio at k=200
      within 0.005 digits/term

Usage:
  PYTHONPATH=<mpmath site-packages> python3 scripts/series_search_mp.py --selftest
  PYTHONPATH=<mpmath site-packages> python3 scripts/series_search_mp.py
  PYTHONPATH=<mpmath site-packages> python3 scripts/series_search_mp.py \
      --range SB:640321:650320 --range SA4:14046:16045 --maxcoeff 1e12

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
from fractions import Fraction
from math import gcd, log10

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from mpmath import mp

# ---------------------------------------------------------------- constants --

# Chudnovsky: SB family at D = 640320, sign -1.
CHUD_D = 640320
CHUD_SIGN = -1
CHUD_AB = (13591409, 545140134)      # (A, B) of the 1988 series
CHUD_DSQ = 10005                     # sqrt-slot: S*pi = 426880*sqrt(10005)
CHUD_REL = (13591409, 545140134, -426880)   # primitive slice relation (a,b,c)
RATE_CHUD = 3 * log10(CHUD_D) - log10(1728)   # 14.181647... digits/term

# Ramanujan 1914: SA(4) family at D = 396, sign +1.
RAM_M = 4
RAM_D = 396
RAM_SIGN = 1
RAM_AB = (1103, 26390)
RAM_DSQ = 2                          # S*pi = 9801*sqrt(2)/4  (x4 integral)
RAM_REL = (4412, 105560, -9801)      # primitive slice relation (a,b,c)

# Declared global sqrt(d) helpers: squarefree small-prime products that occur
# in classical Ramanujan-type identities. Per-candidate kernels of D are added
# on top (this is how D=640320 contributes d=10005).
GLOBAL_D = (1, 2, 3, 5, 6, 7, 10, 15, 21, 33, 35, 65, 77, 105)

DEFAULT_RANGES = [
    ('SB', CHUD_D + 1, CHUD_D + 500),      # just above the champion
    ('SA4', 14046, 14545),                 # above the SA(4) beat threshold
    ('SA6', 1387, 1886),                   # above the SA(6) beat threshold
]


# ------------------------------------------------------------------ helpers --

def sf_kernel(n):
    """Squarefree kernel of n (product of its distinct primes), trial division."""
    n = abs(int(n))
    if n == 0:
        raise ValueError('kernel of 0 undefined')
    k = 1
    p = 2
    while p * p <= n:
        if n % p == 0:
            k *= p
            n //= p
            while n % p == 0:
                n //= p
        p += 1
    return k * n


def v2(n):
    """2-adic valuation of a positive integer."""
    v = 0
    while n % 2 == 0:
        n //= 2
        v += 1
    return v


def helper_set(D):
    """Declared sqrt(d) helpers for candidate D: kernels of D/2^j plus globals."""
    out = set(GLOBAL_D)
    n = int(D)
    for _ in range(v2(n) + 1):
        out.add(sf_kernel(n))
        if n % 2:
            break
        n //= 2
    return sorted(out)


def rate_SB(D):
    return 3 * log10(D) - log10(1728)


def rate_SA(m, D):
    return m * log10(D / m)


def min_beating_D(family):
    """Smallest integer D of a family whose rate strictly beats Chudnovsky."""
    if family == 'SB':
        D = CHUD_D + 1
    elif family.startswith('SA'):
        m = int(family[2:])
        D = max(2, math.floor(m * 10 ** (RATE_CHUD / m)) + 1)
    else:
        raise ValueError(family)
    while not (rate(family, D) > RATE_CHUD):
        D += 1
    return D


def rate(family, D):
    if family == 'SB':
        return rate_SB(D)
    return rate_SA(int(family[2:]), D)


def parse_range(spec, default_sign=None):
    """'SB:640321:640820[:sign]' -> (family, lo, hi, sign)."""
    parts = spec.split(':')
    if len(parts) not in (3, 4):
        raise argparse.ArgumentTypeError(
            f'range spec must be FAMILY:LO:HI[:SIGN], got {spec!r}')
    family, lo, hi = parts[0], int(parts[1]), int(parts[2])
    if family != 'SB' and not family.startswith('SA'):
        raise argparse.ArgumentTypeError(f'unknown family {family!r}')
    sign = int(parts[3]) if len(parts) == 4 else (
        default_sign if default_sign is not None
        else (CHUD_SIGN if family == 'SB' else 1))
    if sign not in (-1, 1):
        raise argparse.ArgumentTypeError('sign must be +1 or -1')
    if lo > hi:
        raise argparse.ArgumentTypeError('lo > hi')
    return family, lo, hi, sign


# ------------------------------------------------------------------- series --

def series_SB(D, sign, prec):
    """S_0, S_1, nterms for w_k = sign^k (6k)!/((3k)!(k!)^3 D^{3k}).

    Coefficient (6k)!/((3k)!(k!)^3) is an integer (product of two multinomial
    coefficients); its update ratio is exact integer division.
    """
    mp.dps = prec + 25
    Dm = mp.mpf(D) ** 3
    cutoff = mp.mpf(10) ** (-(prec + 10))
    s0 = mp.mpf(0)
    s1 = mp.mpf(0)
    coef = 1                      # (6k)!/((3k)!(k!)^3) at k=0
    denom = mp.mpf(1)
    sgn = mp.mpf(1)
    k = 0
    nterms = 0
    while True:
        term = sgn * mp.mpf(coef) / denom
        s0 += term
        s1 += k * term
        nterms += 1
        if abs(term) < cutoff:
            return s0, s1, nterms
        k1 = k + 1
        coef = coef * (6 * k + 6) * (6 * k + 5) * (6 * k + 4) \
            * (6 * k + 3) * (6 * k + 2) * (6 * k + 1) \
            // ((3 * k + 3) * (3 * k + 2) * (3 * k + 1) * k1 * k1 * k1)
        denom *= Dm
        sgn *= sign
        k = k1


def series_SA(m, D, sign, prec):
    """S_0, S_1, nterms for w_k = sign^k (mk)!/((k!)^m D^{mk})."""
    mp.dps = prec + 25
    Dm = mp.mpf(D) ** m
    cutoff = mp.mpf(10) ** (-(prec + 10))
    s0 = mp.mpf(0)
    s1 = mp.mpf(0)
    coef = 1                      # (mk)!/(k!)^m at k=0
    denom = mp.mpf(1)
    sgn = mp.mpf(1)
    k = 0
    nterms = 0
    while True:
        term = sgn * mp.mpf(coef) / denom
        s0 += term
        s1 += k * term
        nterms += 1
        if abs(term) < cutoff:
            return s0, s1, nterms
        num = 1
        for j in range(1, m + 1):
            num *= m * k + j
        k1 = k + 1
        coef = coef * num // k1 ** m
        denom *= Dm
        sgn *= sign
        k = k1


def series(family, D, sign, prec):
    if family == 'SB':
        return series_SB(D, sign, prec)
    return series_SA(int(family[2:]), D, sign, prec)


def term_ratio(family, D, k):
    """Exact |w_{k+1}/w_k| for the bare term (no A+Bk factor), as a Fraction."""
    if family == 'SB':
        num = ((6 * k + 6) * (6 * k + 5) * (6 * k + 4)
               * (6 * k + 3) * (6 * k + 2) * (6 * k + 1))
        den = ((3 * k + 3) * (3 * k + 2) * (3 * k + 1)
               * (k + 1) ** 3 * D ** 3)
    else:
        m = int(family[2:])
        num = 1
        for j in range(1, m + 1):
            num *= m * k + j
        den = (k + 1) ** m * D ** m
    return Fraction(num, den)


# ----------------------------------------------------------------- detector --

def detect(s0, s1, helpers, prec, maxcoeff, maxsteps):
    """Per-slice PSLQ over the declared sqrt(d) helpers.

    A genuine identity (*) has support in exactly one d-slice:
    a*(S_0*pi) + b*(S_1*pi) + c*sqrt(d) = 0. Testing each declared d as its
    own 3-vector is therefore complete, and far cleaner than one stacked
    PSLQ: measured on this code path, an 18-dimensional stack is dominated by
    lattice-noise vectors (~1e-166) that fall below any usable tolerance and
    stop the search after ~5000 steps (~8 s), while a 3-vector stays at
    ~1e-22 noise, exhausts the coefficient bound in ~50 steps (~10 ms), and
    surfaces genuine relations (1e-165..1e-171) immediately.

    Tolerance 10^-(prec+5) sits between the two bands: genuine relations
    floor at ~|coeff| * 10^-(prec+25) (<= ~1e-162 at prec 150 for the
    declared maxcoeff), 3-dimensional lattice noise stays ~1e-22.

    A slice null counts only when PSLQ ended on the coefficient bound; the
    "Norm bound" log line prints on every failure path, so the parsed norm is
    compared against maxcoeff.
    """
    mp.dps = prec + 25
    tol = mp.mpf(10) ** (-(prec + 5))
    pi = +mp.pi
    x0 = +s0 * pi
    x1 = +s1 * pi

    out = {'tol': f'{tol:.3e}', 'slices_tested': 0, 'relations': [],
           'null_slices': 0, 'inconclusive_slices': [], 'seconds': 0.0}
    t_all = time.time()
    for d in helpers:
        xd = +mp.sqrt(mp.mpf(d))
        vec = [x0, x1, xd]
        log = io.StringIO()
        with contextlib.redirect_stdout(log):
            coeffs = mp.pslq(vec, tol=tol, maxcoeff=maxcoeff,
                             maxsteps=maxsteps, verbose=True)
        out['slices_tested'] += 1
        log_text = log.getvalue()
        if coeffs is not None:
            residual = sum(mp.mpf(c) * v for c, v in zip(coeffs, vec))
            out['relations'].append({
                'd': d,
                'coeffs': [int(c) for c in coeffs],
                'residual': f'{abs(residual):.3e}',
                'residual_value': float(abs(residual)),
            })
            continue
        m = re.search(r'Norm bound: (\d+)', log_text)
        norm_bound = int(m.group(1)) if m else None
        if norm_bound is not None and norm_bound >= maxcoeff:
            out['null_slices'] += 1
        else:
            lines = [l for l in log_text.splitlines() if l.strip()]
            out['inconclusive_slices'].append(
                {'d': d, 'termination': lines[-1] if lines else 'no log',
                 'norm_bound': norm_bound,
                 'degenerate_vector': 'one number is too small' in log_text})
    out['seconds'] = round(time.time() - t_all, 3)
    return out


def confirm_hit(a, b, c, d, D, family, sign, prec):
    """Numeric re-verification of a slice relation at prec+150 digits.

    Identity: a*S_0 + b*S_1 + c*sqrt(d)/pi = 0, threshold 1e-100.
    """
    mp.dps = prec + 175 + 25
    s0, s1, _ = series(family, D, sign, prec + 150)
    val = a * s0 + b * s1 + c * mp.sqrt(mp.mpf(d)) / (+mp.pi)
    ok = abs(val) < mp.mpf(10) ** (-100)
    return ok, f'{abs(val):.3e}'


def relation_identity_string(coeffs, d, D, family, sign):
    """Human-readable identity implied by a slice relation, (A,B,c) reduced."""
    a, b, c = coeffs
    g = gcd(gcd(abs(a), abs(b)), abs(c)) or 1
    a, b, c = a // g, b // g, c // g
    fam = 'SB' if family == 'SB' else f'SA({family[2:]})'
    return (f'{fam}, D={D}, sign={sign:+d}, d={d}: '
            f'sum (A + B k) w_k with (A,B)=({a},{b}) = {c}*sqrt({d})/pi')


# -------------------------------------------------------------------- gates --

def proportional(r, known):
    """True iff integer vectors r and known are proportional (r != 0)."""
    if all(x == 0 for x in r):
        return False
    base = next(x for x in r if x)
    fr = [Fraction(x, base) for x in r]
    fk = [Fraction(x) for x in known]
    scale = fr[0] / fk[0] if fk[0] else None
    if scale is None:
        return False
    return all(f == scale * g for f, g in zip(fr, fk))


def gate_chudnovsky(prec, maxcoeff, maxsteps):
    """G1: the champion itself must come out of the detector as a hit."""
    helpers = helper_set(CHUD_D)
    s0, s1, nt = series_SB(CHUD_D, CHUD_SIGN, prec)
    det = detect(s0, s1, helpers, prec, maxcoeff, maxsteps)
    if not det['relations']:
        return False, (f'no relation on any slice '
                       f'({len(det["inconclusive_slices"])} inconclusive)'), det
    rel = next((r for r in det['relations'] if r['d'] == CHUD_DSQ), None)
    if rel is None:
        return False, (f'relations on wrong slices: '
                       f'{[r["d"] for r in det["relations"]]}'), det
    a, b, c = rel['coeffs']
    triple_ok = proportional((a, b, c), CHUD_REL)
    ok, resid = confirm_hit(a, b, c, CHUD_DSQ, CHUD_D, 'SB', CHUD_SIGN, prec)
    detail = (f'rel={rel["coeffs"]} nt={nt} triple_proportional={triple_ok} '
              f'confirm={ok} resid={resid} slices={det["slices_tested"]}')
    return triple_ok and ok, detail, det


def gate_ramanujan(prec, maxcoeff, maxsteps):
    """G2: the Ramanujan identity must come out of the same code path."""
    helpers = helper_set(RAM_D)
    s0, s1, nt = series_SA(RAM_M, RAM_D, RAM_SIGN, prec)
    det = detect(s0, s1, helpers, prec, maxcoeff, maxsteps)
    if not det['relations']:
        return False, (f'no relation on any slice '
                       f'({len(det["inconclusive_slices"])} inconclusive)'), det
    rel = next((r for r in det['relations'] if r['d'] == RAM_DSQ), None)
    if rel is None:
        return False, (f'relations on wrong slices: '
                       f'{[r["d"] for r in det["relations"]]}'), det
    a, b, c = rel['coeffs']
    triple_ok = proportional((a, b, c), RAM_REL)
    ok, resid = confirm_hit(a, b, c, RAM_DSQ, RAM_D, 'SA4', RAM_SIGN, prec)
    detail = (f'rel={rel["coeffs"]} nt={nt} triple_proportional={triple_ok} '
              f'confirm={ok} resid={resid} slices={det["slices_tested"]}')
    return triple_ok and ok, detail, det


def gate_perturbed(prec, maxcoeff, maxsteps):
    """G3: D=640321 (one step off the champion) must NOT register."""
    D = CHUD_D + 1
    helpers = helper_set(D)
    s0, s1, nt = series_SB(D, CHUD_SIGN, prec)
    det = detect(s0, s1, helpers, prec, maxcoeff, maxsteps)
    if not det['relations']:
        return True, (f'no relation on any of {det["slices_tested"]} slices, '
                      f'{det["null_slices"]} exhausted the bound'), det
    for r in det['relations']:
        a, b, c = r['coeffs']
        ok, resid = confirm_hit(a, b, c, r['d'], D, 'SB', CHUD_SIGN, prec)
        if ok:
            return False, f'slice d={r["d"]} CONFIRMED at D={D}', det
    return True, (f'{len(det["relations"])} relation(s) returned, '
                  f'none confirmed'), det


def gate_planted_pslq(prec):
    """G4: a relation planted by construction must be recovered."""
    mp.dps = prec + 25
    x = +mp.sqrt(mp.mpf(2))
    y = (3 * x + 5) / 7                    # 7y - 3x - 5 = 0, exactly
    basis = [x, y, mp.mpf(1)]
    coeffs = mp.pslq(basis, maxcoeff=10**6, maxsteps=200_000)
    if coeffs is None:
        return False, 'no relation found', None
    residual = sum(mp.mpf(c) * v for c, v in zip(coeffs, basis))
    xy_ok = proportional(coeffs[:2], (-3, 7))
    ok = xy_ok and abs(residual) < mp.mpf(10) ** (-(prec // 2))
    return ok, f'coeffs={coeffs} residual={abs(residual):.3e}', coeffs


def gate_truncation(prec):
    """G5: the cutoff tail must sit below 1e-(prec+5), verified deeper."""
    worst = mp.mpf(0)
    for fam_args in (('SB', CHUD_D, CHUD_SIGN), ('SA4', RAM_D, RAM_SIGN)):
        family, D, sign = fam_args
        s0a, _, _ = series(family, D, sign, prec)
        s0b, _, _ = series(family, D, sign, prec + 50)
        worst = max(worst, abs(s0a - s0b))
    ok = worst < mp.mpf(10) ** (-(prec + 5))
    return ok, f'max |S(prec) - S(prec+50)| = {worst:.3e}', worst


def gate_rate_formula(prec):
    """G6: asymptotic rate formula vs exact term ratio at k=2000.

    The formula is the k -> infinity limit of the term ratio; the O(1/k)
    correction is ~0.005 digits/term at k=200 but ~0.0005 at k=2000.
    """
    worst = mp.mpf(0)
    for family, D in (('SB', CHUD_D), ('SA4', RAM_D), ('SA6', 1387)):
        r = term_ratio(family, D, 2000)
        measured = -log10(float(r))
        expected = rate(family, D)
        worst = max(worst, abs(measured - expected))
    ok = float(worst) < 0.005
    return ok, f'max deviation {worst:.5f} digits/term at k=2000', worst


def run_gates(prec, maxcoeff, maxsteps):
    checks = []

    ok, detail, _ = gate_chudnovsky(prec, maxcoeff, maxsteps)
    checks.append(('G1 Chudnovsky identity recovered (SB, D=640320)', ok,
                   detail))

    ok, detail, _ = gate_ramanujan(prec, maxcoeff, maxsteps)
    checks.append(('G2 Ramanujan identity recovered (SA4, D=396)', ok,
                   detail))

    ok, detail, _ = gate_perturbed(prec, maxcoeff, maxsteps)
    checks.append(('G3 perturbed D=640321 does NOT register', ok, detail))

    ok, detail, _ = gate_planted_pslq(prec)
    checks.append(('G4 PSLQ recovers a planted relation', ok, detail))

    ok, detail, _ = gate_truncation(prec)
    checks.append(('G5 truncation tail below 1e-(prec+5)', ok, detail))

    ok, detail, _ = gate_rate_formula(prec)
    checks.append(('G6 rate formula matches exact term ratio', ok, detail))

    print('GATES'.center(78, '='))
    for name, ok, detail in checks:
        print(f'  [{"PASS" if ok else "FAIL"}] {name}')
        print(f'         {detail}')
    all_ok = all(ok for _, ok, _ in checks)
    verdict = ('all gates passed' if all_ok
               else 'GATE FAILURE: no null result may be reported')
    print(f'  -> {verdict}')
    return {'passed': all_ok,
            'checks': [{'name': n, 'ok': bool(o), 'detail': str(d)}
                       for n, o, d in checks]}


# --------------------------------------------------------------------- scan --

def scan(ranges, prec, maxcoeff, maxsteps, progress_every=100):
    results = {'candidates_tested': 0, 'confirmed_hits': [],
               'unconfirmed_relations': [], 'inconclusive_terminations': [],
               'per_range': []}

    for family, lo, hi, sign in ranges:
        dmin = min_beating_D(family)
        lo_eff = max(lo, dmin)
        rec = {'family': family, 'sign': sign, 'D_lo_declared': lo,
               'D_lo_effective': lo_eff, 'D_hi': hi,
               'rate_at_lo': rate(family, lo_eff) if lo_eff <= hi else None,
               'tested': 0, 'hits': 0}
        if lo_eff > hi:
            print(f'  [{family}] declared range entirely below the rate '
                  f'threshold (D_min={dmin}); skipped')
            results['per_range'].append(rec)
            continue

        print(f'  [{family} sign={sign:+d}] D = {lo_eff}..{hi} '
              f'({hi - lo_eff + 1} candidates, rate >= '
              f'{rate(family, lo_eff):.4f} digits/term)')
        t0 = time.time()
        for D in range(lo_eff, hi + 1):
            s0, s1, nt = series(family, D, sign, prec)
            helpers = helper_set(D)
            det = detect(s0, s1, helpers, prec, maxcoeff, maxsteps)
            rec['tested'] += 1
            results['candidates_tested'] += 1

            for r in det['relations']:
                a, b, c = r['coeffs']
                ok, resid = confirm_hit(a, b, c, r['d'], D, family, sign,
                                        prec)
                entry = {'family': family, 'D': D, 'sign': sign,
                         'd': r['d'], 'coeffs': [a, b, c], 'nterms': nt,
                         'confirmed': ok,
                         'residual_at_prec300': resid,
                         'identity': relation_identity_string(
                             [a, b, c], r['d'], D, family, sign),
                         'slice_residual': r['residual'],
                         'seconds': det['seconds']}
                if ok:
                    results['confirmed_hits'].append(entry)
                    rec['hits'] += 1
                    print(f'  ** HIT: {entry["identity"]}')
                else:
                    results['unconfirmed_relations'].append(entry)
                    print(f'  ?? relation at D={D}, d={r["d"]} failed '
                          f'confirmation ({resid})')

            if det['inconclusive_slices']:
                results['inconclusive_terminations'].append(
                    {'family': family, 'D': D,
                     'slices': det['inconclusive_slices']})

            done = rec['tested']
            if done % progress_every == 0:
                el = time.time() - t0
                print(f'    {done:>6}/{hi - lo_eff + 1}  ({el:6.1f}s)  '
                      f'hits={rec["hits"]} '
                      f'inconclusive={len(results["inconclusive_terminations"])}',
                      flush=True)

        rec['seconds'] = round(time.time() - t0, 2)
        results['per_range'].append(rec)

    results['null_result_covers_declared_space'] = (
        not results['confirmed_hits']
        and not results['inconclusive_terminations'])
    return results


def print_scan_summary(results):
    print('SERIES SEARCH (declared space)'.center(78, '='))
    print(f'  candidates tested:   {results["candidates_tested"]:,}')
    print(f'  confirmed hits:      {len(results["confirmed_hits"])}')
    for h in results['confirmed_hits']:
        print(f'    {h["identity"]}  (confirm resid {h["residual_at_prec300"]})')
    print(f'  unconfirmed rels:    {len(results["unconfirmed_relations"])}')
    print(f'  inconclusive terms:  {len(results["inconclusive_terminations"])}')
    for u in results['inconclusive_terminations'][:10]:
        print(f'    {u["family"]} D={u["D"]}: {u["termination"]}')
    print(f'  null result covers the declared space: '
          f'{results["null_result_covers_declared_space"]}')


# --------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument('--prec', type=int, default=150)
    ap.add_argument('--maxcoeff', type=float, default=1e12)
    ap.add_argument('--maxsteps', type=int, default=200_000)
    ap.add_argument('--range', dest='ranges', action='append', default=None,
                    help='FAMILY:LO:HI[:SIGN], repeatable; default: three '
                         '500-candidate windows (SB, SA4, SA6)')
    ap.add_argument('--out', default=None)
    ap.add_argument('--selftest', action='store_true',
                    help='run the gates only')
    args = ap.parse_args()

    maxcoeff = int(args.maxcoeff)
    if maxcoeff <= 0:
        ap.error('--maxcoeff must be a positive integer height bound')

    out_path = args.out or os.path.join(
        REPO, 'results',
        'series_search_gates.json' if args.selftest else 'series_search_mp.json')

    mp.dps = args.prec + 25

    report = {'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
              'prec_digits': args.prec, 'maxcoeff': maxcoeff,
              'maxsteps': args.maxsteps,
              'target_rate_digits_per_term': RATE_CHUD,
              'global_d_helpers': list(GLOBAL_D)}

    report['gates'] = run_gates(args.prec, maxcoeff, args.maxsteps)
    if not report['gates']['passed']:
        report['aborted'] = 'gate failure'
        json.dump(report, open(out_path, 'w'), indent=2)
        print(f'\nwrote {out_path}')
        return 1

    if args.selftest:
        json.dump(report, open(out_path, 'w'), indent=2)
        print(f'\nwrote {out_path}')
        return 0

    ranges = ([parse_range(s) for s in args.ranges]
              if args.ranges else
              [parse_range(f'{f}:{lo}:{hi}')
               for f, lo, hi in DEFAULT_RANGES])

    print()
    t0 = time.time()
    report['scan'] = scan(ranges, args.prec, maxcoeff, args.maxsteps)
    report['scan']['total_seconds'] = round(time.time() - t0, 2)
    print_scan_summary(report['scan'])

    json.dump(report, open(out_path, 'w'), indent=2)
    print(f'\nwrote {out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())