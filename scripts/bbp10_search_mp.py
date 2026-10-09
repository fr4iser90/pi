#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Repaired search for base-10 BBP-type identities for pi (paper Section 3.1).

The original search (phase2_investigation1_lis_pslq.py) evaluated its series
through Python floats and then asked for a relative error below 1e-30, i.e.
below the ~1e-16 floor of double precision. No candidate could ever pass, so
"Hits: 0" said nothing about mathematics. This runner fixes that and, more
importantly, ships the controls that were missing:

  gate 1  the known base-16 BBP identity must register as HIT,
  gate 2  a perturbed variant of it must NOT,
  gate 3  PSLQ must recover an integer relation that was planted by
          construction (no silent "no relation found" for a working detector),
  gate 4  the linearity shortcut (S_b precomputation) must reproduce a direct
          summation, and the shift identity S_(b+q) = q*S_b - q/b must hold.

If any gate fails, nothing here may be reported as a null result.

Two statements are then made at true precision:

  A) PSLQ over {S_1, S_3, S_4, S_5, S_6, S_7, S_8, S_9, pi, 1}. Every candidate
     in the declared search space is an integer combination of these eight
     series plus a rational, so a relation with a nonzero pi coefficient would
     cover the whole space and far more (any coefficient height up to
     --maxcoeff). This is the decisive test.

  B) The exhaustive rerun of the declared job files (scripts/jobs/
     params_chunk_*.json) at true precision, plus a count of *distinct*
     coefficient vectors: the declared job list counts permutations of the
     same sum several times, so its size overstates the space.

Usage:
  PYTHONPATH=<mpmath site-packages> python3 scripts/bbp10_search_mp.py --selftest
  PYTHONPATH=<mpmath site-packages> python3 scripts/bbp10_search_mp.py

Copyright (c) 2025 Patrick Böhme
Licensed under Creative Commons Attribution 4.0 International (CC BY 4.0)
"""

import argparse
import contextlib
import glob
import io
import json
import os
import sys
import time
from fractions import Fraction

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from mpmath import mp

import phase2_investigation1_lis_pslq as pslq_mod

# ptype -> sign of each (a_i, b_i) slot, following the PATTERNS definitions.
SIGN_MASKS = {1: (1,), 2: (1, -1), 3: (1, -1, -1), 4: (1, -1, -1, -1)}

# b values occurring in the declared job space, reduced modulo the base.
BASIS_B = (1, 3, 4, 5, 6, 7, 8, 9)


# ---------------------------------------------------------------- series core --

def series_sum(b, d=10, q=10, prec=200):
    """S(b, d, q) = sum_{k>=0} q^-k / (d*k + b), in base-q BBP shape."""
    mp.dps = prec + 25
    qm = mp.mpf(q)
    coef = mp.mpf(1)
    cutoff = mp.mpf(10) ** (-(prec + 10))
    total = mp.mpf(0)
    k = 0
    while True:
        term = coef / (d * k + b)
        total += term
        if abs(term) < cutoff:
            return total
        k += 1
        coef /= qm


def coeff_vector(ptype, params):
    """(a, b) slot list -> sparse integer vector {b: coefficient}.

    Slots sharing a denominator are merged: 4/(10k+1) - 2/(10k+1) is 2/(10k+1),
    which is the same real number and therefore the same candidate.
    """
    out = {}
    for i, sign in enumerate(SIGN_MASKS[ptype]):
        a, b = int(params[2 * i]), int(params[2 * i + 1])
        out[b] = out.get(b, 0) + sign * a
    return tuple(sorted((b, c) for b, c in out.items() if c))


def vector_value(vec, series_by_b, prec):
    mp.dps = prec + 25
    total = mp.mpf(0)
    for b, c in vec:
        total += mp.mpf(c) * series_by_b[b]
    return total


def reduce_vector(vec, q=10):
    """Collapse b > q using S_b = q*S_(b-q) - q/(b-q).

    Returns ((b, coeff), ..., const) with all b <= q; coeff may become
    fractional, which is why the eight b <= 9 series plus 1 span everything.
    """
    out = {}
    const = mp.mpf(0)
    for b, c in vec:
        c = mp.mpf(c)
        while b > q:
            const -= c * q / (b - q)
            b -= q
            c *= q
        out[b] = out.get(b, mp.mpf(0)) + c
    return tuple(sorted((b, c) for b, c in out.items() if c != 0)), const


# --------------------------------------------------------------------- gates --

def gate_bbp16(prec, hit_digits):
    """The 1997 BBP identity is exact, so it must come out as HIT."""
    bbp16 = {
        'name': 'BBP-16 (Bailey-Boronin-Plouffe 1997)',
        'structure': lambda k, c1, b1, c2, b2, c3, b3, c4, b4: (
            c1 / (8 * k + b1) - c2 / (8 * k + b2)
            - c3 / (8 * k + b3) - c4 / (8 * k + b4)),
    }
    hit, rel, _ = pslq_mod.test_pattern(bbp16, (4, 1, 2, 4, 1, 5, 1, 6),
                                        target_prec=prec, base=16,
                                        hit_digits=hit_digits)
    return hit, rel


def gate_bbp16_broken(prec, hit_digits):
    """Same shape, one denominator perturbed: must NOT be a HIT."""
    ok, rel, _ = gate_bbp16_variant(prec, hit_digits, 7)
    return not ok, rel


def gate_bbp16_variant(prec, hit_digits, last_denominator):
    bbp16 = {
        'name': 'BBP-16 variant',
        'structure': lambda k, c1, b1, c2, b2, c3, b3, c4, b4: (
            c1 / (8 * k + b1) - c2 / (8 * k + b2)
            - c3 / (8 * k + b3) - c4 / (8 * k + b4)),
    }
    return pslq_mod.test_pattern(bbp16, (4, 1, 2, 4, 1, 5, 1, last_denominator),
                                 target_prec=prec, base=16,
                                 hit_digits=hit_digits)


def gate_planted_pslq(prec, maxcoeff):
    """PSLQ must find a relation we planted on purpose."""
    mp.dps = prec + 25
    series = {b: series_sum(b, 10, 10, prec) for b in BASIS_B}
    planted = 7 * series[1] - 13 * series[3] + 29 * series[5] - 101
    basis = [planted] + [series[b] for b in BASIS_B] + [+mp.pi, mp.mpf(1)]
    coeffs = mp.pslq(basis, maxcoeff=maxcoeff, maxsteps=200_000)
    if coeffs is None:
        return False, None, None
    residual = sum(mp.mpf(c) * x for c, x in zip(coeffs, basis))
    return coeffs[0] != 0 and abs(residual) < mp.mpf(10) ** (-(prec // 2)), \
        coeffs, residual


def gate_linearity(prec, hit_digits):
    """The S_b shortcut must equal a direct summation of the same series."""
    declared_b = (1, 3, 4, 5, 6, 7, 8, 9, 11, 13, 14, 15, 16)
    series = {b: series_sum(b, 10, 10, prec) for b in declared_b}
    cases = [
        (1, [4, 1]),
        (2, [4, 1, 2, 4]),
        (3, [4, 1, 2, 4, 1, 5]),
        (4, [4, 1, 2, 13, 4, 9, 4, 16]),
    ]
    worst = mp.mpf(0)
    for ptype, params in cases:
        vec = coeff_vector(ptype, params)
        shortcut = vector_value(vec, series, prec)
        signs = SIGN_MASKS[ptype]

        def direct(k, *flat, signs=signs):
            return sum(signs[i] * flat[2 * i] / (10 * k + flat[2 * i + 1])
                       for i in range(len(signs)))

        direct_value = pslq_mod.series_evaluate(direct, params, n_terms=10000,
                                                prec=prec + 25, base=10)
        worst = max(worst, abs(shortcut - direct_value) / abs(+mp.pi))
    return worst < mp.mpf(10) ** (-(prec - 5)), worst


def gate_shift_identity(prec):
    """S_b = q*S_(b-q) - q/(b-q) for b > q; the reduction step depends on it."""
    mp.dps = prec + 25
    worst = mp.mpf(0)
    for b in (11, 13, 14, 15, 16, 21):
        lhs = series_sum(b, 10, 10, prec)
        rhs = 10 * series_sum(b - 10, 10, 10, prec) - mp.mpf(10) / (b - 10)
        worst = max(worst, abs(lhs - rhs) / abs(lhs))
    return worst < mp.mpf(10) ** (-(prec - 5)), worst


def run_gates(prec, hit_digits, maxcoeff):
    checks = []

    hit, rel = gate_bbp16(prec, hit_digits)
    checks.append(('BBP-16 identity registers as HIT', hit,
                   f'rel err {rel:.3e}'))

    ok, rel = gate_bbp16_broken(prec, hit_digits)
    checks.append(('perturbed BBP-16 does NOT register', ok,
                   f'rel err {rel:.3e}'))

    ok, coeffs, residual = gate_planted_pslq(prec, maxcoeff)
    checks.append(('PSLQ recovers a planted relation', ok,
                   f'coeffs={coeffs} residual={residual}'))

    ok, worst = gate_linearity(prec, hit_digits)
    checks.append(('linearity shortcut == direct summation', ok,
                   f'max deviation {worst:.3e}'))

    ok, worst = gate_shift_identity(prec)
    checks.append(('shift identity S_b = 10*S_(b-10) - 10/(b-10)', ok,
                   f'max deviation {worst:.3e}'))

    print('GATES'.center(78, '='))
    for name, ok, detail in checks:
        print(f'  [{"PASS" if ok else "FAIL"}] {name}  ({detail})')
    all_ok = all(ok for _, ok, _ in checks)
    print(f'  -> {"all gates passed" if all_ok else "GATE FAILURE: no null result may be reported"}')
    return {'passed': all_ok,
            'checks': [{'name': n, 'ok': bool(o), 'detail': str(d)}
                       for n, o, d in checks]}


# -------------------------------------------------------------------- pslq ----

def pslq_superset(prec, maxcoeff, hit_digits, maxsteps=200_000):
    """Search every integer relation among the eight basis series, pi and 1."""
    mp.dps = prec + 25
    series = {b: series_sum(b, 10, 10, prec) for b in BASIS_B}
    basis = [series[b] for b in BASIS_B] + [+mp.pi, mp.mpf(1)]

    # maxsteps has to be large enough that the run ends on the coefficient
    # bound, not on the step limit; ending on the step limit says nothing.
    t0 = time.time()
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        coeffs = mp.pslq(basis, maxcoeff=maxcoeff, maxsteps=maxsteps,
                         verbose=True)
    elapsed = time.time() - t0
    steps = [line for line in log.getvalue().splitlines() if line.strip()]
    termination = steps[-1] if steps else 'no log'

    out = {'basis_b': list(BASIS_B), 'prec_digits': prec,
           'maxcoeff': maxcoeff, 'relation': None,
           'relation_residual': None, 'seconds': round(elapsed, 2),
           'steps': len(steps), 'termination': termination,
           'exhausted_coefficient_bound': 'Norm bound' in termination}
    if coeffs is not None:
        residual = sum(mp.mpf(c) * x for c, x in zip(coeffs, basis))
        pi_coeff = coeffs[len(BASIS_B)]
        out['relation'] = list(map(int, coeffs))
        out['relation_residual'] = f'{abs(residual):.3e}'
        out['pi_coefficient'] = int(pi_coeff)
        out['covers_search_space'] = pi_coeff != 0

    print('PSLQ SUPERSET TEST'.center(78, '='))
    print(f'  basis: {[f"S_{b}" for b in BASIS_B]} + pi + 1 '
          f'at {prec} digits, maxcoeff={maxcoeff:g}')
    if coeffs is None:
        print(f'  no integer relation with coefficient height <= {maxcoeff:g}')
    else:
        print(f'  relation: {out["relation"]}')
        print(f'  residual: {out["relation_residual"]}, '
              f'pi coefficient: {out["pi_coefficient"]}')
    print(f'  {out["steps"]} steps: {termination}')
    if coeffs is None and not out['exhausted_coefficient_bound']:
        print('  WARNING: ended without reaching the coefficient bound; '
              'this is not a null result')
    print(f'  {elapsed:.2f}s')
    return out


# ------------------------------------------------------------------- rerun ----

def rerun_declared(jobs_glob, prec, hit_digits, progress_every=400_000):
    declared_b = sorted({b for path in glob.glob(jobs_glob)
                         for job in json.load(open(path))
                         for b in job['params'][1::2]})
    mp.dps = prec + 25
    series = {b: series_sum(b, 10, 10, prec) for b in declared_b}
    mp.dps = prec + 25
    pi = +mp.pi
    threshold = mp.mpf(10) ** (-hit_digits)

    seen = set()
    reduced_seen = set()
    hits = []
    best_rel, best_vec = None, None
    total = 0

    t0 = time.time()
    for path in sorted(glob.glob(jobs_glob)):
        for job in json.load(open(path)):
            total += 1
            vec = coeff_vector(job['ptype'], job['params'])
            if vec in seen:
                continue
            seen.add(vec)
            rel = abs(vector_value(vec, series, prec) - pi) / pi
            if rel < threshold:
                hits.append({'vector': [[b, c] for b, c in vec],
                             'rel_error': f'{rel:.3e}'})
            if best_rel is None or rel < best_rel:
                best_rel, best_vec = rel, vec
            if total % progress_every == 0:
                print(f'  {total:>10,} jobs  ({time.time() - t0:6.1f}s) '
                      f'distinct={len(seen):,} hits={len(hits)} '
                      f'best={best_rel:.3e}', flush=True)

    for vec in seen:
        reduced_seen.add(reduce_vector(vec))

    elapsed = time.time() - t0
    out = {
        'jobs_declared': total,
        'distinct_coefficient_vectors': len(seen),
        'distinct_after_shift_reduction': len(reduced_seen),
        'prec_digits': prec,
        'hit_digits': hit_digits,
        'hits': hits,
        'best': {'vector': [[b, c] for b, c in best_vec],
                 'rel_error': f'{best_rel:.3e}'},
        'seconds': round(elapsed, 2),
    }

    print('EXHAUSTIVE RERUN (true precision)'.center(78, '='))
    print(f'  declared jobs:            {total:,}')
    print(f'  distinct coefficient vec: {len(seen):,}')
    print(f'  distinct after shift red: {len(reduced_seen):,}')
    print(f'  hits (rel err < 1e-{hit_digits}): {len(hits)}')
    for h in hits[:10]:
        print(f'    {h}')
    print(f'  best: {best_vec} -> {best_rel:.3e}')
    print(f'  {elapsed:.1f}s')
    return out


def reduced_coefficients(vec, q=10):
    """Exact integer/rational coefficients of a candidate in the reduced basis.

    Returns (coefficients over b <= q, constant) as Fractions, using
    S_b = q*S_(b-q) - q/(b-q).
    """
    coeffs = {}
    const = Fraction(0)
    for b, c in vec:
        c = Fraction(c)
        while b > q:
            const -= c * q / (b - q)
            b -= q
            c *= q
        coeffs[b] = coeffs.get(b, Fraction(0)) + c
    return list(coeffs.values()), const


def coverage_report(jobs_glob, multiplier=60):
    """Measure how large an integer relation a declared candidate implies.

    A candidate is sum_b c_b S_b. After the shift reduction it becomes
    sum_b c'_b S_b + r (b <= q), where 60*c'_b and 60*r are integers because
    the only denominators introduced are b - q in {1..6}. Equality with pi is
    therefore the integer relation

        sum (60 c'_b) S_b + (60 r) * 1 - 60 * pi = 0,

    so a PSLQ run up to maxcoeff M rules the candidate out as soon as its
    height below stays < M. This function measures that height over the whole
    declared space instead of asserting it.
    """
    seen = set()
    jobs = 0
    max_height = 0
    max_denominator = 1
    non_integral = 0

    for path in sorted(glob.glob(jobs_glob)):
        for job in json.load(open(path)):
            jobs += 1
            vec = coeff_vector(job['ptype'], job['params'])
            if vec in seen:
                continue
            seen.add(vec)
            coeffs, const = reduced_coefficients(vec)
            scaled = [Fraction(multiplier) * c for c in coeffs + [const]]
            denominators = [c.denominator for c in scaled]
            max_denominator = max(max_denominator, *denominators)
            if any(d != 1 for d in denominators):
                non_integral += 1
                continue
            max_height = max(max_height, max(abs(c.numerator) for c in scaled))

    out = {'jobs_declared': jobs, 'distinct_vectors': len(seen),
           'multiplier': multiplier,
           'all_integral_after_multiplier': non_integral == 0,
           'max_denominator_needed': max_denominator,
           'max_relation_height': max_height,
           'pi_coefficient_of_relation': multiplier}
    print('COVERAGE OF THE PSLQ TEST'.center(78, '='))
    print(f'  distinct vectors examined:  {len(seen):,}')
    print(f'  all coefficients integral after x{multiplier}: '
          f'{out["all_integral_after_multiplier"]} '
          f'(max denominator needed {max_denominator})')
    print(f'  implied integer relation height <= {max_height:,} '
          f'(pi coefficient {multiplier})')
    return out


def recheck_old_candidates(path, prec):
    """Re-evaluate the previously stored 'top candidates' at true precision."""
    if not os.path.exists(path):
        return None
    mp.dps = prec + 25
    declared_b = (1, 3, 4, 5, 6, 7, 8, 9, 11, 13, 14, 15, 16)
    series = {b: series_sum(b, 10, 10, prec) for b in declared_b}
    pi = +mp.pi
    rows = []
    for entry in json.load(open(path))[:8]:
        params = [int(x) for x in entry['params'].strip('()').split(',')]
        ptype = len(params) // 2
        vec = coeff_vector(ptype, params)
        rel = abs(vector_value(vec, series, prec) - pi) / pi
        rows.append({'params': entry['params'],
                     'claimed_error': entry['error'],
                     'rel_error_measured': f'{rel:.3e}'})
        print(f'  {entry["params"]}: claimed {entry["error"]:.2e} '
              f'measured {rel:.3e}')
    return rows


# --------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--prec', type=int, default=150)
    ap.add_argument('--hit-digits', type=int, default=pslq_mod.HIT_DIGITS)
    ap.add_argument('--maxcoeff', type=float, default=1e12)
    ap.add_argument('--jobs', default=os.path.join(REPO, 'scripts', 'jobs',
                                                   'params_chunk_*.json'))
    ap.add_argument('--old-candidates', default=os.path.join(REPO, 'results',
                                                             'top_candidates.json'))
    ap.add_argument('--out', default=None,
                    help='default: results/bbp10_search_mp.json, '
                         'results/bbp10_gates.json with --selftest')
    ap.add_argument('--selftest', action='store_true',
                    help='run the gates only')
    args = ap.parse_args()

    out_path = args.out or os.path.join(
        REPO, 'results',
        'bbp10_gates.json' if args.selftest else 'bbp10_search_mp.json')

    if args.prec < 2 * args.hit_digits + 20:
        ap.error(f'--prec must be >= {2 * args.hit_digits + 20} for a '
                 f'{args.hit_digits}-digit hit threshold')

    report = {'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
              'prec_digits': args.prec, 'hit_digits': args.hit_digits}

    report['gates'] = run_gates(args.prec, args.hit_digits, int(args.maxcoeff))
    if not report['gates']['passed']:
        report['aborted'] = 'gate failure'
        json.dump(report, open(out_path, 'w'), indent=2)
        print(f'\nwrote {out_path}')
        return 1

    if args.selftest:
        json.dump(report, open(out_path, 'w'), indent=2)
        print(f'\nwrote {out_path}')
        return 0

    print('\nOLD TOP CANDIDATES AT TRUE PRECISION'.center(78, '='))
    report['old_candidates'] = recheck_old_candidates(args.old_candidates,
                                                      args.prec)

    print()
    report['pslq'] = pslq_superset(args.prec, int(args.maxcoeff),
                                   args.hit_digits)
    if report['pslq']['relation'] is None and \
            not report['pslq']['exhausted_coefficient_bound']:
        report['pslq_inconclusive'] = (
            'PSLQ stopped before the coefficient bound; no statement about '
            'relations up to maxcoeff is implied')
    print()
    report['rerun'] = rerun_declared(args.jobs, args.prec, args.hit_digits)
    print()
    report['coverage'] = coverage_report(args.jobs)
    report['pslq_covers_declared_space'] = (
        report['pslq']['relation'] is None
        and report['pslq']['exhausted_coefficient_bound']
        and report['coverage']['all_integral_after_multiplier']
        and report['coverage']['max_relation_height'] < int(args.maxcoeff))
    print(f'\nPSLQ null result rules out the declared space: '
          f'{report["pslq_covers_declared_space"]}')

    json.dump(report, open(out_path, 'w'), indent=2)
    print(f'\nwrote {out_path}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
