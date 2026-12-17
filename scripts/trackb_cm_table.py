#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Track B.1, steps 1-2: CM table for the nine class-number-one
(Heegner) discriminants.

For each d in {1,2,3,7,11,19,43,67,163} — exactly the imaginary quadratic
fields with class number 1 (Baker-Heegner-Stark) — compute the CM point
tau_d, the singular modulus j(tau_d), and verify the structural facts by
measurement, not by citation:

  gate A  class number: the number of reduced binary quadratic forms of
          discriminant -D is exactly 1 (the Baker-Heegner-Stark input).
  gate B  self-test: j(tau) at tau = i (disc -4) reproduces the known
          value 1728 — the q-expansion / eta-product code path is correct.
  gate C  integrality: j(tau_d) is a rational integer (class number 1 =>
          the singular modulus is a rational integer). Measured: fractional
          part and imaginary part < 1e-180 relative.
  gate D  known-value cross-check: the classically tabulated values
          (0, 1728, -3375, 8000, -32768, -884736, -640320^3) match exactly.
  gate E  convergence: tightening the q-expansion cutoff by 25 terms moves
          j by < 1e-180 relative.

j is computed via  j = E_4^3 / Delta,  Delta = q * prod (1-q^n)^24,
E_4 = 1 + 240 * sum sigma_3(n) q^n,  at mp.dps = 250.

This is the data foundation for Track B candidate generation (plan B.2
step 3): the singular moduli are the CM constants a base-10 BBP
construction would have to consume. No BBP identity is claimed here.

Usage:
  PYTHONPATH=<mpmath site-packages> python3 scripts/trackb_cm_table.py
"""

import json
import math
import os
import sys
import time

from mpmath import mp, mpf, mpc, exp, pi, sqrt, floor

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (d, discriminant, reduced form (a,b,c)); disc = b^2-4ac < 0, reduced means
# |b| <= a <= c and b >= 0 when |b| == a or a == c. All nine have a = 1.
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

# Classically tabulated class-number-one singular moduli. -43 and -67 are
# deliberately NOT asserted from memory; they are computed fresh and the
# integrality gate (C) is the verification for them.
KNOWN = {
    -3: 0,
    -4: 1728,
    -7: -3375,
    -8: 8000,
    -11: -32768,
    -19: -884736,
    -163: -(640320 ** 3),
}


def sigma3(n):
    """sum of cubes of the divisors of n."""
    s = 0
    i = 1
    while i * i <= n:
        if n % i == 0:
            s += i ** 3
            j = n // i
            if j != i:
                s += j ** 3
        i += 1
    return s


def count_reduced_forms(disc):
    """Number of reduced binary quadratic forms (a,b,c) with b^2-4ac=disc.
    Reduced: |b| <= a <= c, and b >= 0 when |b| == a or a == c. This count
    is the class number h(disc)."""
    D = -disc
    cnt = 0
    a = 1
    while 3 * a * a <= D:
        for b in range(-a, a + 1):
            if (b * b - disc) % (4 * a) != 0:
                continue
            c = (b * b - disc) // (4 * a)
            if c <= 0:
                continue
            if not (abs(b) <= a <= c):
                continue
            if (abs(b) == a or a == c) and b < 0:
                continue
            cnt += 1
        a += 1
    return cnt


def singular_modulus(a, b, c, dps=250, extra_terms=0):
    """j(tau) for the CM point tau = (-b + i*sqrt(-disc))/(2a) of the
    reduced form (a,b,c), via j = E_4^3 / Delta at mp.dps = dps.

    Returns (j, tau, q, N) where j is an mpf (real, up to ~1e-250 imag)."""
    disc = b * b - 4 * a * c
    D = -disc
    mp.dps = dps
    tau = (-mpf(b) + mpc(0, 1) * sqrt(mpf(D))) / (2 * mpf(a))
    q = exp(2 * pi * mpc(0, 1) * tau)
    # |q| = exp(-pi*sqrt(D)/a); set the q-expansion cutoff from that.
    log10_inv_q = math.pi * math.sqrt(D) / (a * math.log(10))
    N = int(270 / log10_inv_q) + 15 + extra_terms
    E4 = mpf(1)
    qn = mpf(1)
    for n in range(1, N + 1):
        qn *= q
        E4 += 240 * mpf(sigma3(n)) * qn
    prod = mpf(1)
    qn = mpf(1)
    for n in range(1, N + 1):
        qn *= q
        prod *= (1 - qn) ** 24
    Delta = q * prod
    j = E4 ** 3 / Delta
    return j, tau, q, N


def nearest_int(x):
    return floor(x.real + mpf('0.5'))


def main():
    t_start = time.time()
    rows = []
    gateA_all = True   # class number == 1
    gateB_all = True   # self-test j(i) == 1728
    gateC_all = True   # integrality
    gateD_all = True   # known-value cross-check
    gateE_all = True   # convergence

    for (d, disc, (a, b, c)) in HEEGNER:
        j, tau, q, N = singular_modulus(a, b, c, dps=250)
        jr = j.real
        # Gate C: integrality (fractional + imaginary part tiny, relative).
        scale = max(mpf(1), abs(jr))
        tol = mpf(10) ** (-180) * scale
        frac = abs(jr - nearest_int(jr))
        imag = abs(j.imag)
        c_ok = bool(frac < tol and imag < tol)
        gateC_all = gateC_all and c_ok

        # Gate E: convergence — recompute with 25 more terms.
        j2, _, _, _ = singular_modulus(a, b, c, dps=250, extra_terms=25)
        move = abs(j2 - j) / scale
        e_ok = bool(move < mpf(10) ** (-180))
        gateE_all = gateE_all and e_ok

        # Gate D: known-value cross-check.
        known = KNOWN.get(disc)
        j_int = int(nearest_int(jr))
        if known is not None:
            d_ok = (j_int == known)
            d_detail = 'computed %d vs known %d' % (j_int, known)
        else:
            d_ok = True   # computed fresh; integrality gate is the check
            d_detail = 'computed fresh (no asserted known value)'
        gateD_all = gateD_all and d_ok

        rows.append({
            'd': d, 'disc': disc, 'form': [a, b, c],
            'tau': str(tau), 'q_abs': str(abs(q)),
            'j': j_int, 'j_str': mp.nstr(jr, 30),
            'class_number_forms': count_reduced_forms(disc),
            'integrality_frac': mp.nstr(frac, 3),
            'convergence_move': mp.nstr(move, 3),
            'known_match': d_ok, 'known_detail': d_detail,
            'q_terms': N,
        })
        print('d=%3d disc=%4d form=(%d,%d,%d) h=%d j=%d  frac=%s  '
              'move=%s  known=%s'
              % (d, disc, a, b, c, count_reduced_forms(disc), j_int,
                 mp.nstr(frac, 3), mp.nstr(move, 3),
                 'OK' if d_ok else 'MISMATCH'), flush=True)

    # Gate B: self-test — j(i) must be 1728.
    j_i, _, _, _ = singular_modulus(1, 0, 1, dps=250)
    j_i_int = int(nearest_int(j_i))
    gateB_all = (j_i_int == 1728)
    print('\nSelf-test j(tau=i) = %d (expect 1728): %s'
          % (j_i_int, 'PASS' if gateB_all else 'FAIL'), flush=True)

    gateA_all = all(r['class_number_forms'] == 1 for r in rows)

    all_ok = gateA_all and gateB_all and gateC_all and gateD_all \
        and gateE_all
    verdict = ('all gates passed' if all_ok else 'GATE FAILURE')

    report = {
        'generated': time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        'method': 'j = E_4^3 / Delta, Delta = q*prod(1-q^n)^24, '
                  'E_4 = 1+240*sum sigma_3(n) q^n, mp.dps=250',
        'heegner_d': [h[0] for h in HEEGNER],
        'rows': rows,
        'gates': {
            'A_class_number_is_one': gateA_all,
            'B_selftest_j_i_is_1728': gateB_all,
            'C_integrality': gateC_all,
            'D_known_values_match': gateD_all,
            'E_convergence': gateE_all,
            'all_passed': all_ok,
        },
        'elapsed_seconds': round(time.time() - t_start, 2),
    }

    out_path = os.path.join(REPO, 'results', 'trackb_cm_table.json')
    with open(out_path, 'w') as fh:
        json.dump(report, fh, indent=2)

    print('\nGATES'.center(70, '='))
    print('  A class number == 1 (reduced-form count): %s'
          % ('PASS' if gateA_all else 'FAIL'))
    print('  B self-test j(i) == 1728: %s' % ('PASS' if gateB_all else 'FAIL'))
    print('  C integrality of j(tau_d): %s' % ('PASS' if gateC_all else 'FAIL'))
    print('  D known values match: %s' % ('PASS' if gateD_all else 'FAIL'))
    print('  E convergence: %s' % ('PASS' if gateE_all else 'FAIL'))
    print('  -> %s' % verdict)
    print('\nwrote %s (%.1fs)' % (out_path, time.time() - t_start))
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())