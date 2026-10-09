"""bellard_algorithm.py

Implementierung der Bellard-Formel zur Berechnung von π mit hoher
Präzision und eine Hilfsfunktion zur Extraktion der n-ten Dezimalstelle.

Referenz der Formel (Bellard): https://bellard.org/pi/pi_n2/pi_n2.html

Hinweis: Für sehr große Positionen (n >> 1e4) ist diese Implementierung
langsam; für Produktionsläufe sollte ein binär‑gesplitteter Chudnovsky
Algorithmus oder spezialisierte Bibliotheken verwendet werden.
"""
from mpmath import mp, mpf, floor


def bellard_pi(dps=50, max_terms=100000):
    """
    Berechnet π mittels der Bellard-Reihe mit der geforderten Dezimalpräzision.

    Args:
        dps (int): gewünschte Dezimalpräzision (mp.dps wird gesetzt).
        max_terms (int): maximale Anzahl Summanden (Sicherheitslimit).

    Returns:
        mpf: Näherung von π mit mindestens dps Dezimalstellen (ungefähr).
    """
    mp.dps = max(10, int(dps))

    two = mpf(2)
    S = mpf(0)

    # Bellard's series:
    # pi = 1/2^6 * sum_{n=0}^\n
    #        (-1)^n / 2^{10 n} * ( -2^5/(4n+1) - 1/(4n+3)
    #                                + 2^8/(10n+1) - 2^6/(10n+3)
    #                                - 2^2/(10n+5) - 2^2/(10n+7) + 1/(10n+9) )

    # Abbruchkriterium: |term| < 10^{-(dps+5)}
    tol = mp.power(10, -(mp.dps + 5))

    n = 0
    while True:
        # compute denominator 2^(10*n)
        denom = mp.power(two, 10 * n)

        sign = -1 if (n % 2 == 1) else 1

        # inner combination according to Bellard
        inner = ( - (2 ** 5) / (4 * n + 1)
                  - 1 / (4 * n + 3)
                  + (2 ** 8) / (10 * n + 1)
                  - (2 ** 6) / (10 * n + 3)
                  - (2 ** 2) / (10 * n + 5)
                  - (2 ** 2) / (10 * n + 7)
                  + 1 / (10 * n + 9) )

        term = mpf(sign) * mpf(inner) / denom
        S += term

        if mp.fabs(term) < tol:
            break

        n += 1
        if n >= max_terms:
            break

    pi_approx = S / mpf(2 ** 6)
    return +pi_approx


def bellard_nth_decimal_digit(n, extra=50):
    """
    Extrahiert die n-te Dezimalziffer von π (1-indexed) durch
    Berechnung von π mit Bellard bis zu ausreichender Präzision.

    Args:
        n (int): Position der gesuchten Dezimalstelle (1-indexed).
        extra (int): zusätzliche Ziffern zur Sicherheit (Default 50).

    Returns:
        int: die n-te Dezimalstelle (0-9)
    """
    if n < 1:
        raise ValueError("n muss >= 1 sein")

    # Setze Präzision: n Ziffern + Sicherheits-Extra
    dps = int(n + extra)
    pi_val = bellard_pi(dps=dps)

    # Skaliere und extrahiere
    scaled = pi_val * mp.power(10, n)
    digit = int(floor(scaled) % 10)
    return digit


if __name__ == "__main__":
    print("Bellard-Implementation Test:\n")
    test_positions = [1, 2, 3, 10, 100]

    for pos in test_positions:
        try:
            d = bellard_nth_decimal_digit(pos, extra=20)
            print(f"Position {pos:6d}: Digit = {d}")
        except Exception as e:
            print(f"Position {pos:6d}: Fehler - {e}")

