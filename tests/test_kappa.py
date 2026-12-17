"""Gates for the kappa measurement (paper Section 3.2).

Section 3.2 used to quote kappa as int(log(n)**2), i.e. the hypothesis printed
as evidence. These tests are what makes the replacement trustworthy:

* the instrument is checked against the *definition* of kappa with exact
  rational interval arithmetic, not against another run of itself;
* positions with a planted 0-run or 9-run must return exactly the run length
  plus one, and the interval test must show that one less digit is not enough;
* a position whose next digit is neither 0 nor 9 must return 1 -- the
  instrument must be unable to invent a window;
* seeded random digits must come out at the barrier-free reference
  distribution P(kappa > k) = 2*10^-k, otherwise "pi matches the reference"
  would say nothing;
* the kappa values the paper now quotes for n = 100, 1e3, 1e4, 1e5 are
  recomputed from scratch against the stored result file.
"""

import json
import math
import os
import random
import sys
from fractions import Fraction

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), 'scripts'))

import kappa_measure as km

real_kappa = km.kappa_at

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT = os.path.join(REPO, 'results', 'kappa_measurement.json')

PI_60 = '141592653589793238462643383279502884197169399375105820974944'
SQRT2_40 = '4142135623730950488016887242096980785696'
E_40 = '7182818284590452353602874713526624977572'


def determined(lo: Fraction, hi: Fraction, n: int, delta: int) -> bool:
    """Is the n-th decimal digit the same for every y in [lo, hi] widened by
    the error radius 10^-(n+delta)?  This is the definition kappa is supposed
    to measure, written with exact rationals only."""
    radius = Fraction(1, 10 ** (n + delta))
    return math.floor((lo - radius) * 10 ** n) == math.floor((hi + radius) * 10 ** n)


def minimal_delta(lo: Fraction, hi: Fraction, n: int, limit: int = 20):
    for delta in range(1, limit + 1):
        if determined(lo, hi, n, delta):
            return delta
    return None


def planted(n: int, run: int, kind: str) -> tuple[str, Fraction]:
    """A digit string with a run of exactly `run` 0s (kind 'z') or 9s (kind 'n')
    starting after position n, terminated by a non-zero digit."""
    filler = '1234567890' * 8
    tail = filler[:n] + ('0' * run if kind == 'z' else '9' * run) + \
        ('5' if kind == 'z' else '4') + filler[:25]
    return tail, Fraction(int(tail), 10 ** len(tail))


@pytest.mark.parametrize('run', [0, 1, 2, 5, 9])
@pytest.mark.parametrize('kind', ['z', 'n'])
def test_kappa_equals_the_interval_definition(run, kind):
    digits, x = planted(20, run, kind)
    got = km.kappa_at(digits, 20)
    want = minimal_delta(x, x, 20)
    assert want is not None, 'interval definition did not terminate'
    assert got == want == run + 1, f'kappa {got}, definition {want}, planted run {run}'
    # one digit less must genuinely fail, or the test has no power
    if run + 1 > 1:
        assert not determined(x, x, 20, run), 'claimed kappa is not minimal'


def test_negative_control_invents_no_window():
    """Next digit neither 0 nor 9 -> a single guard digit suffices."""
    digits, x = planted(20, 0, 'z')
    assert digits[20] not in '09'
    assert km.kappa_at(digits, 20) == 1
    assert determined(x, x, 20, 1)


def test_chudnovsky_matches_known_pi_digits():
    assert km.pi_digit_string(60) == PI_60


def test_sqrt2_and_e_digit_strings():
    assert km.sqrt_digit_string(2, 40) == SQRT2_40
    assert km.e_digit_string(40) == E_40


def test_kappa_on_pi_enclosure_is_minimal():
    """Check the reported kappa against the interval definition for real
    positions of pi, using an exact enclosure of pi."""
    D = 3200
    digits = km.pi_digit_string(D)
    lo = Fraction(int('3' + digits), 10 ** D)
    hi = lo + Fraction(1, 10 ** D)          # floor(10^D pi) lies in [lo, lo+10^-D]
    # 761..763 lie in front of / inside the run of six 9s starting at 762;
    # 78 and 2948 are shorter 9-runs; 1, 2, 200, 1000 have no run behind them.
    for n in (1, 2, 78, 200, 761, 762, 763, 1000, 2948):
        got = km.kappa_at(digits, n)
        assert determined(lo, hi, n, got), f'n={n}: kappa {got} not sufficient'
        if got > 1:
            assert not determined(lo, hi, n, got - 1), f'n={n}: kappa {got} not minimal'
    assert km.kappa_at(digits, 761) >= 5, 'the run at 762 must show up as a window'


def test_random_digits_are_barrier_free():
    """Reference distribution: P(kappa > k) = 2*10^-k, mean 1 + 2/9."""
    positions = 40_000
    digits = km.random_digit_string(positions + 40, seed=7)
    kap, censored = km.kappa_table(digits, positions)
    assert sum(censored) == 0
    counts = [0] * 12
    for n in range(1, positions + 1):
        counts[min(kap[n], 11)] += 1
    for k in range(1, 5):
        above = sum(counts[k + 1:])
        expected = positions * 2.0 * 10.0 ** -k
        tol = 5 * math.sqrt(expected) + 1
        assert abs(above - expected) < tol, f'P(kappa > {k}) = {above}, expected {expected}'
    mean = sum(v for v in kap[1:]) / positions
    assert abs(mean - (1 + 2 / 9)) < 0.01


def test_instrument_cannot_be_a_formula(monkeypatch):
    """Sabotage control: a kappa that ignores the digits must fail the planted
    cases, otherwise the planted test proves nothing about the instrument."""
    fakes = {'constant 1': lambda d, n: 1,
             'constant 20': lambda d, n: 20,
             'the log^2 formula': lambda d, n: int(math.log(n) ** 2),
             'off by one': lambda d, n: real_kappa(d, n) + 1}
    for name, fake in fakes.items():
        monkeypatch.setattr(km, 'kappa_at', fake)
        wrong = [(run, kind) for run in (0, 1, 2, 5, 9) for kind in ('z', 'n')
                 if km.kappa_at(planted(20, run, kind)[0], 20) != run + 1]
        assert wrong, f'sabotaged instrument ({name}) passed every planted case'


def test_run_lengths_are_forward_correct():
    """The backward scan must agree with a naive forward count."""
    rng = random.Random(11)
    s = ''.join(rng.choice('01293456789') for _ in range(300))
    zeros, nines = km.run_lengths(s)
    for i in range(len(s)):
        for ch, arr in (('0', zeros), ('9', nines)):
            r = 0
            while i + r < len(s) and s[i + r] == ch:
                r += 1
            assert arr[i] == r, f'index {i}, digit {ch}'


def test_a_failed_gate_fails_the_command(tmp_path, monkeypatch, capsys):
    """The paper and README promise a non-zero exit code when a gate fails.  A gate that cannot
    fail the process cannot block anything, so this pins the exit path, not the gate logic: the
    gate verdict is fed in, the plumbing around it is what is under test."""
    monkeypatch.setattr(km, 'run_controls', lambda digits, k1: ({'K_x': {'ok': False}}, False))
    out = str(tmp_path / 'report.json')

    assert km.main(['--selftest', '--positions', '60', '--out', out]) == 1
    with open(out, encoding='utf-8') as f:
        assert json.load(f)['gates_passed'] is False

    monkeypatch.setattr(km, 'run_controls', lambda digits, k1: ({'K_x': {'ok': True}}, True))
    assert km.main(['--selftest', '--positions', '60', '--out', out]) == 0
    with open(out, encoding='utf-8') as f:
        assert json.load(f)['gates_passed'] is True
    capsys.readouterr()


@pytest.fixture(scope='module')
def measured():
    """The stored run plus a fresh recomputation of the whole kappa table."""
    if not os.path.exists(RESULT):
        pytest.skip('measurement not run yet')
    with open(RESULT, 'r', encoding='utf-8') as f:
        data = json.load(f)
    digits = km.pi_digit_string(data['config']['positions'] + data['config']['margin'])
    kap, censored = km.kappa_table(digits, data['config']['positions'])
    return data, digits, kap, censored


def test_stored_measurement_is_reproducible_and_passed_its_gates(measured):
    data, digits, kap, censored = measured
    assert data['gates_passed'] is True, 'stored run failed a gate'
    # every published count, not just a sample, has to come out of a fresh run
    fresh = {}
    for k, c in ((k, sum(1 for v in kap[1:] if v == k))
                 for k in range(1, max(kap[1:]) + 1)):
        if c:
            fresh[str(k)] = c
    assert fresh == data['pi']['counts']
    assert sum(censored) == data['pi']['censored_positions'] == 0
    assert digits[:1000] == km.pi_digit_string(1000)


def test_section_3_2_positions_have_no_window(measured):
    """The four positions the paper tabulates: claimed vs measured."""
    data, digits, kap, _ = measured
    for row in data['pi']['positions_from_section_3_2']:
        n = row['n']
        assert kap[n] == row['kappa_measured'], f"n={n}: {kap[n]} != {row['kappa_measured']}"
        assert kap[n] < row['kappa_claimed_in_section_3_2'], f'n={n}'


def test_measurement_rejects_the_log_squared_formula(measured):
    """Old table: kappa = int(ln n)^2. The recomputed table must not show it."""
    data, digits, kap, _ = measured
    n_max = data['config']['positions']
    prefix_max = max(kap[1:])
    mean = sum(kap[1:]) / n_max
    assert prefix_max <= 2 * math.log10(n_max) + 2, f'prefix max {prefix_max} not O(log n)'
    assert prefix_max * 10 < math.log(n_max) ** 2, 'grew like log^2 n after all'
    assert abs(mean - (1 + 2 / 9)) < 1e-3, f'mean {mean} is not the equidistribution value'
    # stronger than comparing the tabulated position: not even the worst kappa
    # seen anywhere up to n reaches the value the old table claimed for n
    running = 0
    for row in sorted(data['pi']['positions_from_section_3_2'], key=lambda r: r['n']):
        running = max(running, max(kap[1:row['n'] + 1]))
        assert running * 3 < row['kappa_claimed_in_section_3_2'], (
            f"n={row['n']}: worst kappa so far {running} vs claimed "
            f"{row['kappa_claimed_in_section_3_2']}")


# --- §3.3 / Appendix B: the p-adic numbers the paper now quotes ---------------------------------
#
# v_p is defined on nonzero rationals, so v_p(pi - p/q) has no value (§3.3, defect 1).  What is
# defined — and what §3.3 and Appendix B now quote — is v_2(10^n) = v_5(10^n) = n and the
# valuations of the continued-fraction denominators of pi; both are recomputed here.  Those
# denominators are pinned to the published sequence first: the retracted "O(1/log^2 q)" numbers were
# computed over continued-fraction *tail* denominators, a different sequence.


def _vp(m: int, p: int) -> int:
    m, c = abs(int(m)), 0
    while m % p == 0:
        m //= p
        c += 1
    return c


def _cf_denominators(n_terms: int, digits: int = 400) -> list[int]:
    """Denominators of the first n_terms convergents of pi, by exact integer Euclid.

    A continued fraction run on an mpf loses digits at every reciprocal, so the denominator
    sequence is only trustworthy while the quotients stay small; the retracted O(1/log^2 q)
    numbers were in any case computed over continued-fraction *tail* denominators, which is a
    different sequence.  Euclid on floor(pi*10^D)/10^D uses the same digit string the kappa
    measurement uses and no floating point at all.
    """
    num, den = int('3' + km.pi_digit_string(digits)), 10 ** digits
    quotients = []
    for _ in range(n_terms):
        assert den != 0, 'the rational expansion terminated early'
        a = num // den
        quotients.append(a)
        num, den = den, num - a * den

    qkm2, qkm1, out = 1, 0, []
    for a in quotients:
        q = a * qkm1 + qkm2
        out.append(q)
        qkm2, qkm1 = qkm1, q
    return out


def test_valuations_of_the_extraction_denominator_are_exactly_n():
    for n in (10, 10**2, 10**3, 10**4, 10**5):
        assert _vp(10**n, 2) == n and _vp(10**n, 5) == n


def test_cf_denominator_valuations_have_no_decay_law():
    den = _cf_denominators(24)
    # pinned to the published sequence before any valuation is read off it
    assert den[:10] == [1, 7, 106, 113, 33102, 33215, 66317, 99532, 265381, 364913]
    assert den[-1] == 1709690779483
    assert all(den[i] < den[i + 1] for i in range(len(den) - 1)), 'denominators must grow'
    assert max(den) < 10**21
    twos = [_vp(q, 2) for q in den]
    fives = [_vp(q, 5) for q in den]
    assert twos.count(0) == 15, "half the denominators are odd: no decay, mostly zero"
    assert max(twos) == 6 and den[twos.index(6)] == 567663097408
    assert max(fives) == 2 and den[fives.index(2)] == 1142027682075
    # v_2 = 6 and v_5 = 2 occur at log2 q ~ 39 and 40, i.e. at the largest denominators of the
    # list rather than the smallest — the opposite of decay in q.
    assert math.log2(den[twos.index(6)]) > 38 and math.log2(den[fives.index(2)]) > 39
    assert math.log2(den[-1]) > 40

