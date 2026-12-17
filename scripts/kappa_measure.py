#!/usr/bin/env python3
"""Measure the carry-isolation window kappa(n) of Section 3.2.

Definition actually measured
---------------------------
For a real x and a position n let d_n(x) = floor(10^n x) mod 10 and
f_n(x) = {10^n x}.  An approximation that is known to within an absolute
error of 10^-(n+delta) pins down 10^n x inside an interval of half-width
10^-delta, so d_n(x) is determined if and only if

    f_n(x) not in (0, 10^-delta) union (1 - 10^-delta, 1).

The minimal such delta -- the kappa of Section 3.2, "extra precision
needed such that digit n is stable" -- is therefore

    kappa(x, n) = r(x, n) + 1,

where r(x, n) is the length of the run of 0s (if f_n < 1/2) or of 9s (if
f_n > 1/2) that starts immediately after position n.  This is an identity,
not a model: f_n < 10^-delta means precisely that digits n+1 .. n+delta are
all 0, and 1 - f_n < 10^-delta means they are all 9.  A position whose next
digit is neither 0 nor 9 needs one guard digit and nothing more.

Digits come from an exact integer Chudnovsky computation (binary splitting,
no floating point at any step), so the string carries no rounding error and
r is exact up to the last computed digit; positions whose run reaches the
end of the string are reported as censored rather than measured.

Controls (all must pass before any number is quoted)
---------------------------------------------------
K1  known answer: the integer Chudnovsky digits equal the mpmath digits.
K2  planted positive: strings with a run of exactly k 0s, resp. exactly k
    9s, after position n must return kappa = k + 1.
K3  planted negative: positions whose next digit is not 0 or 9 must return
    kappa = 1 -- the instrument may not invent a window.
K4  independent arithmetic: recompute d_n with mpmath at n + delta digits
    for sampled positions.  Disagreements must be a subset of the predicted
    0-run positions and must occur at least once; a test that cannot fire
    proves nothing.
K5  statistical control: seeded pseudo-random digits must give
    P(kappa > k) = 2 * 10^-k, which is the barrier-free reference the pi
    distribution is then compared against.

Usage
-----
  python3 scripts/kappa_measure.py --selftest          # controls only
  python3 scripts/kappa_measure.py                     # the measurement
  python3 scripts/kappa_measure.py --positions 20000   # smaller sweep
"""

from __future__ import annotations

import argparse
import json
import math
import os
import random
import statistics
import sys
import time

A = 13591409
B = 545140134
C = 640320
PI_FACTOR = 426880          # pi = 426880 * sqrt(10005) * Q / Bs


def digits_per_term() -> float:
    """Decimal digits gained per Chudnovsky term, from the term ratio."""
    k = 10**7
    ratio = 8 * ((6 * k - 1) * (6 * k - 3) * (6 * k - 5)) / (k**3 * C**3)
    return -math.log10(ratio)


def chudnovsky_scaled(digits: int, guard: int = 20) -> int:
    """Return floor(10**digits * pi) as an exact integer.

    Series:  1/pi = 12 / C^(3/2) * sum_k (-1)^k (6k)! (A + B k) / ((3k)! (k!)^3 C^(3k))
    With G_0 = 1, (6k)!/(6k-6)! = 8 (3k)(3k-1)(3k-2) (6k-1)(6k-3)(6k-5) and
    (3k)!/(3k-3)! = (3k)(3k-1)(3k-2), so G_k / G_(k-1) = -8 (6k-1)(6k-3)(6k-5) /
    (k^3 C^3)  -- check k = 1: G_1 = -720 / (6 C^3) = -120 / C^3.  The sum is
    S = sum_k (A + B k) G_k and pi = 426880 * sqrt(10005) / S.

    Binary splitting on a half-open index range [a, b) returns (P, Q, Bs) with
        P  = prod_{k=a}^{b-1} p_k,   Q = prod_{k=a}^{b-1} q_k,
        Bs = sum_{k=a}^{b-1} w_k (prod_{j=a}^{k} p_j)(prod_{j=k+1}^{b-1} q_j),
    so that Bs / Q = sum_k w_k prod_{j=a}^{k} (p_j / q_j).  The merge is
        Bs(a,b) = Bs(a,m) Q(m,b) + P(a,m) Bs(m,b).
    Index 0 is degenerate (q_0 = 0), so p_0 = q_0 = 1 is used there, which
    makes G_0 = 1 as required.
    """
    total = digits + guard
    n_terms = int(total / digits_per_term()) + 3

    def bs(a: int, b: int):
        if a == 0:
            p, q = 1, 1
        else:
            p = -8 * (6 * a - 1) * (6 * a - 3) * (6 * a - 5)
            q = a**3 * C**3
        if b - a == 1:
            return p, q, (A + B * a) * p
        m = (a + b) // 2
        pa, qa, ba = bs(a, m)
        pb, qb, bb = bs(m, b)
        return pa * pb, qa * qb, ba * qb + pa * bb

    _P, Q, Bs = bs(0, n_terms)
    sqrt10005 = math.isqrt(10005 * 10 ** (2 * total))
    return (PI_FACTOR * sqrt10005 * Q) // (Bs * 10**guard)


def _allow_int_strings(digits: int) -> None:
    """Python >= 3.11 refuses int -> str beyond 4300 digits unless asked."""
    if hasattr(sys, "set_int_max_str_digits"):
        need = digits + 1000
        if sys.get_int_max_str_digits() < need:
            sys.set_int_max_str_digits(need)


def pi_digit_string(digits: int) -> str:
    """Fractional digits of pi; position n (1-based) is at index n - 1."""
    _allow_int_strings(digits)
    s = str(chudnovsky_scaled(digits))
    if len(s) != digits + 1:
        raise RuntimeError(f"expected {digits + 1} digits, got {len(s)}")
    return s[1:]


def sqrt_digit_string(radix: int, digits: int) -> str:
    """Fractional digits of sqrt(radix) (non-square radix), exact."""
    _allow_int_strings(digits)
    value = math.isqrt(radix * 10 ** (2 * digits))
    return str(value)[len(str(math.isqrt(radix))):]


def e_digit_string(digits: int, guard: int = 25) -> str:
    """Fractional digits of e from sum_k 1/k!, fixed point with guard digits."""
    _allow_int_strings(digits)
    term = 10 ** (digits + guard)
    total = term
    k = 1
    while True:
        term //= k
        if term == 0:
            break
        total += term
        k += 1
    return str(total // 10**guard)[1:]


def random_digit_string(digits: int, seed: int = 20261009) -> str:
    rng = random.Random(seed)
    return "".join(str(rng.randrange(10)) for _ in range(digits))


def run_lengths(digits: str) -> tuple[list[int], list[int]]:
    """Length of the 0-run and of the 9-run starting at each index."""
    n = len(digits)
    zeros = [0] * n
    nines = [0] * n
    zc = nc = 0
    for i in range(n - 1, -1, -1):
        ch = digits[i]
        zc = zc + 1 if ch == "0" else 0
        nc = nc + 1 if ch == "9" else 0
        zeros[i] = zc
        nines[i] = nc
    return zeros, nines


def kappa_at(digits: str, n: int) -> int:
    """kappa(n) at a single position, read straight off the digits."""
    ch = digits[n]
    if ch not in ("0", "9"):
        return 1
    r = 0
    while n + r < len(digits) and digits[n + r] == ch:
        r += 1
    return r + 1


def kappa_table(digits: str, positions: int) -> tuple[list[int], list[int]]:
    """kappa(n) and a censoring flag for n = 1..positions."""
    zeros, nines = run_lengths(digits)
    L = len(digits)
    kap = [0] * (positions + 1)
    cen = [0] * (positions + 1)
    for n in range(1, positions + 1):
        r = zeros[n] or nines[n]
        visible = L - n
        if r >= visible:
            cen[n] = 1
        kap[n] = r + 1
    return kap, cen


def summarize(kap: list[int], positions: int) -> dict:
    counts: dict[int, int] = {}
    for n in range(1, positions + 1):
        counts[kap[n]] = counts.get(kap[n], 0) + 1
    return {
        "counts": {str(k): counts[k] for k in sorted(counts)},
        "mean": sum(k * c for k, c in counts.items()) / positions,
        "max": max(counts),
    }


def tail_probabilities(counts: dict[str, int], positions: int, upto: int = 7) -> dict:
    numeric = {int(k): v for k, v in counts.items()}
    out = {}
    for k in range(1, upto + 1):
        above = sum(c for j, c in numeric.items() if j > k)
        expected = 2.0 * 10.0**-k
        out[str(k)] = {
            "measured_P_kappa_greater": round(above / positions, 8),
            "equidistributed_P": expected,
            "count": above,
        }
    return out


def prefix_maxima(kap: list[int], positions: int, decades: int = 5) -> list[dict]:
    rows = []
    running = 0
    wanted = sorted(10**d for d in range(2, decades + 1))
    for n in range(1, positions + 1):
        if kap[n] > running:
            running = kap[n]
        if wanted and n == wanted[0]:
            rows.append({"n": n, "prefix_max_kappa": running})
            wanted.pop(0)
    return rows


def decade_table(kap: list[int], positions: int) -> list[dict]:
    rows = []
    lo = 1
    while lo <= positions:
        hi = min(lo * 10 - 1, positions)
        window = kap[lo:hi + 1]
        rows.append({
            "n_from": lo,
            "n_to": hi,
            "mean_kappa": round(sum(window) / len(window), 5),
            "max_kappa": max(window),
            "count_kappa_ge_4": sum(1 for v in window if v >= 4),
        })
        lo = hi + 1
    return rows


def known_answer_check(n_digits: int, ours: str) -> dict:
    """K1: exact integer Chudnovsky digits vs mpmath's digits."""
    try:
        import mpmath as mp
    except Exception as exc:  # pragma: no cover - environment dependent
        return {"available": False, "error": f"{type(exc).__name__}: {exc}",
                "equal": False, "digits": n_digits}
    mp.mp.dps = n_digits + 10
    theirs = mp.nstr(mp.pi, n_digits + 2, strip_zeros=False)
    if not theirs.startswith("3."):
        return {"available": True, "error": f"unexpected nstr form: {theirs[:20]!r}",
                "equal": False, "digits": n_digits}
    theirs = theirs[2:]
    compared = min(len(theirs), n_digits)
    first_mismatch = None
    for i in range(compared):
        if ours[i] != theirs[i]:
            first_mismatch = i
            break
    return {
        "available": True,
        "digits": compared,
        "equal": first_mismatch is None and compared == n_digits,
        "first_mismatch_index": first_mismatch,
        "ours_head": ours[:30],
        "mpmath_head": theirs[:30],
    }


def distant_known_answer(long_digits: str, distant: int) -> dict:
    """K6: the long digit string must agree with mpmath far from the start."""
    try:
        import mpmath as mp
    except Exception as exc:  # pragma: no cover - environment dependent
        return {"available": False, "error": f"{type(exc).__name__}: {exc}",
                "equal": False, "digits": distant}
    mp.mp.dps = distant + 10
    theirs = mp.nstr(mp.pi, distant + 2, strip_zeros=False)
    if not theirs.startswith("3."):
        return {"available": True, "equal": False, "digits": distant,
                "error": f"unexpected nstr form: {theirs[:20]!r}"}
    theirs = theirs[2:]
    compared = min(len(theirs), distant, len(long_digits))
    mismatch = next((i for i in range(compared) if theirs[i] != long_digits[i]), None)
    return {
        "available": True,
        "digits": compared,
        "equal": mismatch is None and compared == distant,
        "first_mismatch_index": mismatch,
        "tail_ours": long_digits[compared - 20:compared],
        "tail_mpmath": theirs[compared - 20:compared],
    }


def prefix_consistency(long_digits: str, positions: int, margin: int) -> dict:
    """K7: an independent run at a shorter length must be a prefix of the long one."""
    short_len = min(positions // 4, len(long_digits)) + margin
    short = pi_digit_string(short_len)
    shared = min(len(short), len(long_digits))
    mismatch = next((i for i in range(shared) if short[i] != long_digits[i]), None)
    return {
        "short_run_digits": short_len,
        "digits_compared": shared,
        "equal": mismatch is None,
        "first_mismatch_index": mismatch,
    }


def mp_digits(n: int, _cache: dict[int, str] = {}) -> str:
    """Fractional digits of pi from mpmath at dps = n (rounded, independent path)."""
    import mpmath as mp

    if n not in _cache:
        mp.mp.dps = n + 1
        _cache[n] = mp.nstr(mp.pi, n + 2, strip_zeros=False)[2:]
    return _cache[n]


def independent_arithmetic_check(exact: str, positions: int, deltas=(1, 2, 3),
                                 max_n: int = 1200, per_class: int = 40) -> dict:
    """K4: compare d_n computed by mpmath at n+delta digits with the exact digit.

    A computation of length n+delta can only get d_n wrong when a 0-run or a
    9-run at n+1 is at least delta long; which of the two actually flips
    depends on the direction of the rounding error, which is not modelled.
    The testable statement is therefore: errors must be a subset of the
    predicted positions, and there must be at least one error (else the test
    has no power).
    """
    zeros, nines = run_lengths(exact)
    rng = random.Random(4242)
    report = {}
    for delta in deltas:
        predicted = [n for n in range(1, min(positions, max_n) + 1)
                     if zeros[n] >= delta or nines[n] >= delta]
        controls = [n for n in range(1, min(positions, max_n) + 1)
                    if n not in set(predicted)]
        sample = predicted[:per_class] + rng.sample(controls, per_class)
        errors, checked = [], 0
        for n in sorted(sample):
            digs = mp_digits(n + delta)
            if len(digs) < n:
                continue
            checked += 1
            if int(digs[n - 1]) != int(exact[n - 1]):
                errors.append(n)
        predset = set(predicted)
        report[str(delta)] = {
            "positions_checked": checked,
            "predicted_positions_in_sample": sum(1 for n in sample if n in predset),
            "mpmath_errors": len(errors),
            "errors_outside_prediction": len([n for n in errors if n not in predset]),
            "error_positions": errors[:10],
        }
    return report


def run_controls(ours: str, k1: dict) -> tuple[dict, bool]:
    gates: dict = {}
    ok = True

    gates["K1_known_answer_chudnovsky_vs_mpmath"] = k1
    ok = ok and bool(k1.get("equal"))

    planted = {}
    filler = "1234567890" * 6
    n = 20
    for k in (1, 2, 5, 11):
        z = filler[:n] + "0" * k + "7" + filler[:20]
        ne = filler[:n] + "9" * k + "2" + filler[:20]
        kz, kn = kappa_at(z, n), kappa_at(ne, n)
        planted[str(k)] = {"kappa_zeros": kz, "kappa_nines": kn,
                           "expected": k + 1, "ok": kz == k + 1 and kn == k + 1}
        ok = ok and planted[str(k)]["ok"]
    gates["K2_planted_boundary"] = planted

    neg = {}
    for d in "12345678":
        t = filler[:n] + d + "0123456789"
        got = kappa_at(t, n)
        neg[d] = got
        ok = ok and got == 1
    gates["K3_negative_control"] = {"next_digit_to_kappa": neg, "expected_all": 1,
                                    "ok": all(v == 1 for v in neg.values())}

    agree = independent_arithmetic_check(ours, min(len(ours), 1200))
    for delta, rep in agree.items():
        rep["sound"] = rep["errors_outside_prediction"] == 0
        rep["fires"] = rep["mpmath_errors"] > 0
        ok = ok and rep["sound"] and rep["fires"]
    gates["K4_independent_arithmetic"] = agree

    rnd_digits = 100_000
    rnd = random_digit_string(rnd_digits + 80)
    kap_r, _ = kappa_table(rnd, rnd_digits)
    sum_r = summarize(kap_r, rnd_digits)
    tail_r = tail_probabilities(sum_r["counts"], rnd_digits)
    for k, row in tail_r.items():
        tol = 4 * math.sqrt(row["equidistributed_P"] / rnd_digits) + 1e-9
        row["ok"] = abs(row["measured_P_kappa_greater"] - row["equidistributed_P"]) < tol
        ok = ok and row["ok"]
    gates["K5_random_digits_control"] = {
        "positions": rnd_digits,
        "mean_kappa": round(sum_r["mean"], 6),
        "expected_mean": round(1 + 2 / 9, 6),
        "tail": tail_r,
    }

    return gates, ok


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--positions", type=int, default=100_000)
    ap.add_argument("--margin", type=int, default=80,
                    help="digits beyond --positions, i.e. longest measurable run")
    ap.add_argument("--control-digits", type=int, default=2000)
    ap.add_argument("--distant-check", type=int, default=100_000,
                    help="digits of the long run re-checked against mpmath (gate K6)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    if hasattr(sys, "set_int_max_str_digits"):
        need = args.positions + args.margin + 1000
        if sys.get_int_max_str_digits() < need:
            sys.set_int_max_str_digits(need)

    t_start = time.time()
    out: dict = {"config": {
        "positions": args.positions,
        "margin": args.margin,
        "definition": "kappa(n) = r(n) + 1, r = run of 0s/9s starting at digit n+1",
        "control_digits": args.control_digits,
    }}

    n_ctrl = min(args.control_digits, args.positions + args.margin)
    control_digits_str = pi_digit_string(n_ctrl)
    k1 = known_answer_check(n_ctrl, control_digits_str)
    gates, gates_ok = run_controls(control_digits_str, k1)
    out["gates"] = gates
    out["gates_passed"] = gates_ok

    if args.selftest:
        out["mode"] = "selftest"
        out["seconds"] = round(time.time() - t_start, 2)
        print(json.dumps(out, indent=2))
        path = args.out or os.path.join("results", "kappa_gates.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
        print(f"wrote {path}", file=sys.stderr)
        return 0 if gates_ok else 1

    digits = args.positions + args.margin
    t0 = time.time()
    s = pi_digit_string(digits)
    t_pi = time.time() - t0

    k6 = distant_known_answer(s, min(args.positions, args.distant_check))
    k7 = prefix_consistency(s, args.positions, args.margin)
    gates["K6_distant_known_answer"] = k6
    gates["K7_prefix_consistency"] = k7
    gates_ok = gates_ok and bool(k6.get("equal")) and bool(k7.get("equal"))
    out["gates"] = gates
    out["gates_passed"] = gates_ok

    kap, cen = kappa_table(s, args.positions)
    summ = summarize(kap, args.positions)

    claimed = {100: 20, 1_000: 50, 10_000: 100, 100_000: 200}
    rows = []
    for n in sorted(claimed):
        if n > args.positions:
            continue
        rows.append({
            "n": n,
            "digit_n": int(s[n - 1]),
            "digit_n_plus_1": int(s[n]),
            "run_after_n": kap[n] - 1,
            "kappa_measured": kap[n],
            "kappa_claimed_in_section_3_2": claimed[n],
            "ln_squared": round(math.log(n) ** 2, 2),
            "censored": bool(cen[n]),
        })

    extremes = [{"n": n, "kappa": kap[n], "digit_n": int(s[n - 1])}
                for n in range(1, args.positions + 1) if kap[n] >= 5]
    extremes.sort(key=lambda r: (-r["kappa"], r["n"]))

    decades = max(2, int(math.floor(math.log10(args.positions))))
    pm = prefix_maxima(kap, args.positions, decades=decades)
    slope = None
    if len(pm) >= 2:
        xs = [math.log10(r["n"]) for r in pm]
        ys = [math.log(r["prefix_max_kappa"]) for r in pm]
        if len(set(xs)) > 1:
            slope = round(statistics.linear_regression(xs, ys)[0], 3)

    ctrl_positions = min(args.positions, 100_000)
    others = {}
    for name, fn in (("sqrt2", lambda d: sqrt_digit_string(2, d)), ("e", e_digit_string)):
        try:
            t0 = time.time()
            sd = fn(ctrl_positions + args.margin)
            sk, _ = kappa_table(sd, ctrl_positions)
            sk_sum = summarize(sk, ctrl_positions)
            others[name] = {
                "positions": ctrl_positions,
                "seconds": round(time.time() - t0, 2),
                "mean_kappa": round(sk_sum["mean"], 6),
                "max_kappa": sk_sum["max"],
                "tail": tail_probabilities(sk_sum["counts"], ctrl_positions),
            }
        except Exception as exc:  # pragma: no cover - control only
            others[name] = {"error": f"{type(exc).__name__}: {exc}"}

    out.update({
        "mode": "measure",
        "pi": {
            "seconds_chudnovsky": round(t_pi, 2),
            "mean_kappa": round(summ["mean"], 6),
            "expected_mean_equidistributed": round(1 + 2 / 9, 6),
            "max_kappa": summ["max"],
            "max_kappa_positions": [r["n"] for r in extremes
                                    if r["kappa"] == summ["max"]][:10],
            "expected_prefix_max_equidistributed": round(math.log10(2 * args.positions), 2),
            "counts": summ["counts"],
            "tail": tail_probabilities(summ["counts"], args.positions),
            "prefix_maxima": pm,
            "prefix_max_slope_log_kappa_vs_log_n": slope,
            "decades": decade_table(kap, args.positions),
            "positions_from_section_3_2": rows,
            "count_kappa_ge_5": len(extremes),
            "kappa_ge_5": extremes[:25],
            "censored_positions": sum(cen),
            "independent_arithmetic_full": independent_arithmetic_check(
                s, args.positions, deltas=(1, 2, 3, 4), max_n=4000, per_class=60),
        },
        "other_irrationals": others,
        "seconds": round(time.time() - t_start, 2),
    })

    print(json.dumps(out, indent=2))
    path = args.out or os.path.join("results", "kappa_measurement.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"wrote {path}", file=sys.stderr)
    return 0 if gates_ok else 1


if __name__ == "__main__":
    sys.exit(main())
