"""Gates for the repaired BBP-10 search (paper Section 3.1).

These encode why the search may not be trusted before it is checked: the
detector has to fire on a known exact identity and stay silent on a perturbed
one, and PSLQ has to find a relation that was planted by construction. Without
gate 1 the "Hits: 0" of the original run is indistinguishable from a detector
that cannot reach its own threshold.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'scripts'))

import bbp10_search_mp as srch

PREC = 100
HIT_DIGITS = 25
MAXCOEFF = 10 ** 4


def test_bbp16_identity_registers_as_hit():
    hit, rel = srch.gate_bbp16(PREC, HIT_DIGITS)
    assert hit, f'exact BBP-16 identity not detected (rel err {rel})'


def test_perturbed_bbp16_does_not_register():
    silent, rel = srch.gate_bbp16_broken(PREC, HIT_DIGITS)
    assert silent, f'perturbed BBP-16 falsely reported as hit (rel err {rel})'


def test_pslq_recovers_planted_relation():
    ok, coeffs, residual = srch.gate_planted_pslq(PREC, MAXCOEFF)
    assert ok, f'planted relation not recovered (coeffs={coeffs})'
    assert coeffs[0] != 0


def test_shift_identity_holds():
    ok, worst = srch.gate_shift_identity(PREC)
    assert ok, f'S_b = 10*S_(b-10) - 10/(b-10) violated by {worst}'


def test_linearity_shortcut_matches_direct_summation():
    ok, worst = srch.gate_linearity(PREC, HIT_DIGITS)
    assert ok, f'S_b precomputation disagrees with direct sum by {worst}'


def test_coefficient_vector_merges_equal_denominators():
    assert srch.coeff_vector(2, [4, 1, 2, 1]) == ((1, 2),)
    assert srch.coeff_vector(4, [4, 1, 2, 13, 4, 9, 4, 16]) == \
        ((1, 4), (9, -4), (13, -2), (16, -4))


def test_hit_threshold_needs_resolvable_precision():
    pattern = {'name': 'trivial', 'structure': lambda k, a, b: a / (10 * k + b)}
    with pytest.raises(ValueError):
        srch.pslq_mod.test_pattern(pattern, (1, 1), target_prec=50,
                                   hit_digits=40)
