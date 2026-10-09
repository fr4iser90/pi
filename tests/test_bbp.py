import pytest

from pi_research.algorithms import bbp_algorithm as bbp


def test_bbp_first_digits():
    """Smoke test: first hex digits of pi's fractional part are known.

    Known sequence (hex): 243F6A...
    """
    first = bbp.pi_bbp_digit_single(1)
    assert isinstance(first, str)
    assert first.lower() == '2'

    seq6 = bbp.pi_bbp_digits(1, num_digits=6)
    assert seq6.lower() == '243f6a'

