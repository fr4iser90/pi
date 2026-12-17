#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Track B.2 step 2 (rest): Eisenstein series E_2, E_4, E_6 at the nine
class-number-one CM points.

Motivation (plan B.2 step 2, "the rest of step 2"): the candidate-generation
battery (results/trackb_candidate_generation.json) found six Ramanujan-type
pi-identities on the CM cube ladder. Route A certification ("prove both sides
are the same modular object") needs the Eisenstein data AT the CM points, not
just the singular moduli j(tau_d). In particular E_2 is QUASI-modular: its
defect under tau -> -1/tau is proportional to 1/pi, and that 1/pi is exactly
the inhomogeneity of every identity A*S0 + B*S1 = q*sqrt(dd)/pi. Computing
E_2/E_4/E_6 here is the raw material for that identification.

Objects (standard normalisation, q = exp(2*pi*i*tau)):
    E_2 = 1 - 24  * sum sigma_1(n) q^n
    E_4 = 1 + 240 * sum sigma_3(n) q^n
    E_6 = 1 - 504 * sum sigma_5(n) q^n
    Delta = q * prod (1-q^n)^24

Gates (all measured, repo style — a value is only reported if its code path is
certified at the operating point):

  G1 quasi-modular fixed point: tau_{-4} = i is the fixed point of tau->-1/tau,
     so E_2(i) = i^2 E_2(i) - (6 i * i)/pi  =>  E_2(i) = 3/pi. The E_2 code
     path AND the anomaly sign are pinned by this single equality.
  G2 fundamental identity: E_4^3 - E_6^2 = 1728 * Delta at every CM point.
     Cross-certifies the E_4, E_6 and Delta q-expansions against each other.
  G3 singular-modulus cross-check: j = E_4^3 / Delta reproduces the classically
     tabulated cube-ladder values (ties this script to trackb_cm_table.py).
  G4 convergence: tightening the q-expansion cutoff by 25 terms moves every
     value by < 1e-180 relative.

This script CLAIMS NO IDENTITY. It produces the CM-point Eisenstein data that
the modular identification (and any base-10 construction) consumes. Any
A*S0+B*S1 = q*sqrt(dd)/pi statement remains a separate certification.

Usage:
  PYTHONPATH=<mpmath site-packages> python3 scripts/trackb_eisenstein_cm.py
"""

import json
import math
import os
import sys
import time

from mpmath import mp, mpf, mpc, exp, pi, sqrt

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (d, discriminant, reduced form (a,b,c)); identical to trackb_cm_table.py.
HEEGNER = [
    (1,   -4,   (1, 0, 1)),
    (2,   -8,   (1, 0, 2)),
    (3,   -3,   (1, 1, 1)),
    (7,   -7,   (1, 1, 2)),
    (11,  -11,  (1, 1, 3)),
    (19,  -19,  (1, 1, 5)),
    (43,  -43,  (1, 1, 11)),
    (67,  -67,  (1, 1, 17)),
    (163, -163, (1, 1, 41)),
]

# Classically tabulated singular moduli (cube ladder), for gate G3. -43/-67
# are computed fresh in trackb_cm_table.py; here we only cross-check the ones
# that are classically asserted.
KNOWN_J = {
    -3: 0,
    -4: 1728,
    -7: -3375,
    -8: 8000,
    -11: -32768,
    -19: -884736,
    -163: -(640320 ** 3),
}


def sigma(n, power):
    """sum of power-th powers of the divisors of n."""
    s = 0
    i = 1
    while i * i <= n:
        if n % i == 0:
            s += i ** power
            j = n // i
            if j != i:
                s += j ** power
        i += 1
    return s


def cm_point(a, b, disc, dps):
    """tau = (-b + i*sqrt(D))/(2a) and q = exp(2*pi*i*tau), D = -disc."""
    D = -disc
    mp.dps = dps
    tau = (-mpf(b) + mpc(0, 1) * sqrt(mpf(D))) / (2 * mpf(a))
    q = exp(2 * pi * mpc(0, 1) * tau)
    return tau, q


def q_cutoff(q, dps, extra_terms=0):
    """Number of q-expansion terms so that |q|^N < 10^-(dps+20)."""
    log10_inv_q = -math.log10(abs(q))
    return int((dps + 20) / log10_inv_q) + 10 + extra_terms


def eisenstein(q, N, dps):
    """Return (E2, E4, E6, Delta) at the given q, summed to N terms."""
    mp.dps = dps
    E2 = mpf(1)
    E4 = mpf(1)
    E6 = mpf(1)
    prod = mpf(1)
    qn = mpf(1)
    for n in range(1, N + 1):
        qn *= q
        E2 -= 24 * mpf(sigma(n, 1)) * qn
        E4 += 240 * mpf(sigma(n, 3)) * qn
        E6 -= 504 * mpf(sigma(n, 5)) * qn
        prod *= (1 - qn) ** 24
    Delta = q * prod
    return E2, E4, E6, Delta


def eisenstein_at(a, b, disc, dps=250, extra_terms=0):
    tau, q = cm_point(a, b, disc, dps)
    N = q_cutoff(q, dps, extra_terms)
    E2, E4, E6, Delta = eisenstein(q, N, dps)
    return tau, q, N, E2, E4, E6, Delta


def nearest_int(x):
    from mpmath import floor
    return floor(x.real + mpf('0.5'))


def main():
    t_start = time.time()
    dps = 250
    rows = []

    # ---- G1: quasi-modular fixed point, E_2(i) = 3/pi (d=1, tau = i). ----
    tau_i, q_i, N_i, E2_i, E4_i, E6_i, Delta_i = eisenstein_at(1, 0, -4, dps)
    target = 3 / pi
    g1_resid = abs(E2_i - target)
    g1_ok = bool(g1_resid < mpf(10) ** (-(dps - 20)))
    print('G1 E_2(tau=i) = %s  vs 3/pi = %s  resid=%s  [%s]'
          % (mp.nstr(E2_i, 20), mp.nstr(target, 20), mp.nstr(g1_resid, 3),
             'PASS' if g1_ok else 'FAIL'), flush=True)

    # ---- Per-CM-point values + gates G2, G3, G4. ----
    g2_all = True
    g3_all = True
    g4_all = True
    for (d, disc, (a, b, c)) in HEEGNER:
        tau, q, N, E2, E4, E6, Delta = eisenstein_at(a, b, disc, dps)

        # G2: E_4^3 - E_6^2 = 1728 * Delta.
        ident = E4 ** 3 - E6 ** 2 - 1728 * Delta
        scale = max(mpf(1), abs(E4) ** 3)
        g2_ok = bool(abs(ident) / scale < mpf(10) ** (-(dps - 20)))
        g2_all = g2_all and g2_ok

        # G3: j = E_4^3 / Delta reproduces the tabulated singular modulus.
        j = E4 ** 3 / Delta
        j_int = int(nearest_int(j))
        known = KNOWN_J.get(disc)
        if known is not None:
            g3_ok = (j_int == known)
        else:
            g3_ok = True   # computed fresh; integrality checked elsewhere
        g3_all = g3_all and g3_ok

        # G4: convergence — recompute with 25 more terms.
        _, _, _, E2b, E4b, E6b, _ = eisenstein_at(a, b, disc, dps,
                                                 extra_terms=25)
        move = max(abs(E2b - E2), abs(E4b - E4), abs(E6b - E6)) / scale
        g4_ok = bool(move < mpf(10) ** (-(dps - 20)))
        g4_all = g4_all and g4_ok

        rows.append({
            'd': d, 'disc': disc, 'form': [a, b, c],
            'tau': str(tau), 'q_abs': mp.nstr(abs(q), 20), 'q_terms': N,
            'E2': mp.nstr(E2, 30), 'E4': mp.nstr(E4, 30),
            'E6': mp.nstr(E6, 30),
            'E2_im': mp.nstr(E2.imag, 3), 'E4_im': mp.nstr(E4.imag, 3),
            'E6_im': mp.nstr(E6.imag, 3),
            'j': j_int,
            'g2_identity_resid': mp.nstr(abs(ident) / scale, 3),
            'g3_known_match': g3_ok,
            'g4_convergence_move': mp.nstr(move, 3),
        })
        print('d=%3d disc=%4d  E2=%s  E4=%s  E6=%s  j=%d  '
              'G2=%s G3=%s G4=%s'
              % (d, disc, mp.nstr(E2, 12), mp.nstr(E4, 12),
                 mp.nstr(E6, 12), j_int,
                 'OK' if g2_ok else 'BAD', 'OK' if g3_ok else 'BAD',
                 'OK' if g4_ok else 'BAD'), flush=True)

    all_ok = g1_ok and g2_all and g3_all and g4_all
    verdict = 'all gates passed' if all_ok else 'GATE FAILURE'

    report = {
        'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'method': 'E2=1-24*sum sigma_1 q^n, E4=1+240*sum sigma_3 q^n, '
                  'E6=1-504*sum sigma_5 q^n, Delta=q*prod(1-q^n)^24, '
                  'mp.dps=%d' % dps,
        'note': 'CM-point Eisenstein data for Route A modular identification. '
                'No pi-identity is claimed or certified here.',
        'rows': rows,
        'gates': {
            'G1_E2_fixed_point_is_3_over_pi': g1_ok,
            'G1_E2_i_resid': mp.nstr(g1_resid, 3),
            'G2_E4cubed_minus_E6squared_is_1728_Delta': g2_all,
            'G3_j_cross_check': g3_all,
            'G4_convergence': g4_all,
            'all_passed': all_ok,
        },
        'elapsed_seconds': round(time.time() - t_start, 2),
    }

    out_path = os.path.join(REPO, 'results', 'trackb_eisenstein_cm.json')
    with open(out_path, 'w') as fh:
        json.dump(report, fh, indent=2)

    print('\nGATES'.center(70, '='))
    print('  G1 E_2(i) == 3/pi (quasi-modular fixed point): %s'
          % ('PASS' if g1_ok else 'FAIL'))
    print('  G2 E_4^3 - E_6^2 == 1728*Delta (every point): %s'
          % ('PASS' if g2_all else 'FAIL'))
    print('  G3 j = E_4^3/Delta cross-check: %s'
          % ('PASS' if g3_all else 'FAIL'))
    print('  G4 convergence: %s' % ('PASS' if g4_all else 'FAIL'))
    print('  -> %s' % verdict)
    print('\nwrote %s (%.1fs)' % (out_path, time.time() - t_start))
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())