"""
Bailey-Borwein-Plouffe Algorithm
Calculates nth HEXADECIMAL digit of Pi in O(log n)
Reference: https://www.maa.org/sites/default/files/pdf/upload_library/22/Chauvenet/Plouffe1996.pdf
"""
from decimal import Decimal, getcontext
from math import floor

# Set a default precision suitable for moderate n
getcontext().prec = 200


def _S(j, n, base=16):
    """Compute the BBP S(j,n) sum for base using modular and floating parts.

    n is zero-indexed exponent (i.e., for digit position d use n=d-1).
    """
    getcontext().prec = max(50, getcontext().prec)
    s = Decimal(0)

    # Left (modular) sum: k = 0..n
    for k in range(0, n + 1):
        denom = 8 * k + j
        # pow with modulus to keep integers small
        t = pow(base, n - k, denom)
        s += Decimal(t) / Decimal(denom)

    # Right (tail) sum: k = n+1 .. until convergence
    k = n + 1
    # tolerance based on precision
    tol = Decimal(10) ** (-(getcontext().prec - 10))
    while True:
        denom = Decimal(8 * k + j)
        term = (Decimal(base) ** Decimal(n - k)) / denom
        if term < tol:
            break
        s += term
        k += 1

    # Return fractional part
    return s - Decimal(floor(s))


def pi_bbp_digit_single(n, b=16):
    """Return the nth hexadecimal digit of pi (1-indexed) as a single hex character."""
    if n < 1:
        raise ValueError("n must be >= 1")

    # convert to zero-indexed
    n0 = n - 1

    s1 = _S(1, n0, b)
    s4 = _S(4, n0, b)
    s5 = _S(5, n0, b)
    s6 = _S(6, n0, b)

    result = (Decimal(4) * s1 - Decimal(2) * s4 - s5 - s6)
    frac = result - Decimal(floor(result))

    digit_value = int((frac * Decimal(b))) % b

    # return hex character
    if b == 16:
        return format(digit_value, 'x')
    else:
        return str(digit_value)


def pi_bbp_digits(n, num_digits=1):
    """
    Get multiple hex digits starting from position n
    
    Args:
        n: starting position
        num_digits: how many digits to return
    """
    digits = []
    for i in range(num_digits):
        digit = pi_bbp_digit_single(n + i)
        digits.append(digit)
    return ''.join(digits)


def bbp_to_decimal_approximation(hex_digits):
    """
    Convert hex string to decimal approximation
    Note: This is approximate, not exact
    
    Args:
        hex_digits: string of hex digits
    
    Returns:
        decimal approximation
    """
    total = Decimal(0)
    for i, char in enumerate(hex_digits):
        value = int(char, 16)
        total += value / (Decimal(16) ** (i + 1))
    return float(total)


if __name__ == "__main__":
    # Test with known positions
    print("Testing BBP Algorithm:")
    print("=" * 50)
    
    test_positions = [1, 2, 3, 10, 100, 1000, 10000]
    
    for pos in test_positions:
        hex_digit = pi_bbp_digit_single(pos)
        print(f"Position {pos:6d}: Hex = {hex_digit}")
    
    print("\nMultiple digits:")
    print(pi_bbp_digits(1, 20))

