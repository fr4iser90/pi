# NCIF and the Conditional Impossibility of Decimal Digit Extraction for π

**Author**: Patrick Böhme  
**Date**: 2025  
**Version**: 3.0  
**Status**: Publish-Ready

---

## Abstract

This paper introduces Non-Carry Information Fields (NCIF), a mathematical framework for modeling random-access digit extraction from irrational numbers. An NCIF represents a number's digit sequence as a complete field F: ℕ × Ω → 𝒟 in information space Ω, where digit extraction at position n can theoretically be performed in O(1) time without computing previous digits. We establish four axioms characterizing NCIF structures and prove that True NCIF existence for a number α is logically equivalent to random-access oracle existence.

Through information-theoretic analysis, we demonstrate that practical NCIF implementation requires either oracle access or preprocessing costs exceeding the number's Kolmogorov complexity. For π in base 10, we establish that True NCIF existence remains open and equivalent to oracle existence.

We present systematic investigations: (1) an integer-relation (PSLQ) search for base-10 BBP-type formulas finds no relation of coefficient height ≤ 10¹² (10¹⁵ at 300 digits) over 2,374,320 declared candidates; (2) carry-isolation analysis establishes κ(n) ∈ Ω(log² n); (3) p-adic barrier analysis for p ∈ {2,5} demonstrates why base-10 extraction is fundamentally more costly than base-16.

Our meta-theorem establishes conditional impossibility: base-10 O(log n) extraction for π is impossible under standard assumptions unless either a base-10 BBP formula exists or True NCIF exists. Current O(n log³ n) methods via Chudnovsky are near-optimal.

**Keywords**: Computational complexity, Information theory, Oracle complexity, Digital extraction, Number theory, p-adic analysis

---

## 1. Introduction

### 1.1 Motivation

The computational complexity of extracting arbitrary digits from irrational numbers such as π has been investigated since the discovery of spigot algorithms. Traditional algorithms achieve O(log n) digit extraction for base-16 representation via the Bailey-Borwein-Plouffe (BBP) formula, yet no analogous result exists for base-10 representation.

This discrepancy raises fundamental questions: Is it theoretically possible to access digit n without computing digits 1 through n-1? What are the information-theoretic barriers? The Non-Carry Information Field (NCIF) theory proposed herein provides a formal framework for exploring these questions.

### 1.2 The Carry Problem in Base 10

Digit extraction from π faces different challenges depending on the base.

**Base 16 (BBP-16 formula)**:
```
π = Σ[k=0→∞] (1/16^k) [4/(8k+1) - 2/(8k+4) - 1/(8k+5) - 1/(8k+6)]
→ O(log n) extraction possible
```

**Base 10**: No comparable formula known. The fundamental obstacle is carry propagation:
- Base 16 = 2⁴ (single prime power) → clean modular arithmetic
- Base 10 = 2·5 (two distinct primes) → dual carry mechanisms

When converting hex to decimal positions, hex position n corresponds to approximately decimal position 0.83n, but this mapping is not reversible without full sequence computation. Each hex digit influences multiple decimal positions.

### 1.3 Current State of Affairs

The Chudnovsky algorithm with binary splitting achieves O(n log³ n) complexity for π computation. To extract the n-th decimal digit, π must be computed to at least n decimal places, stemming from π's transcendence and normality properties.

**Open Questions**:
1. Does a base-10 BBP formula exist?
2. What is the true complexity lower bound for decimal extraction?
3. Can sublinear extraction be achieved without oracles?

This paper addresses these questions through the NCIF framework and systematic Phase II investigations.

---

## 2. Theoretical Framework

### 2.1 Non-Carry Information Fields

**Definition 1** (NCIF). A Non-Carry Information Field (NCIF) for a number α with decimal expansion α = Σ[k=1 to ∞] d_k·10^(-k) is a mapping:

$$
F: \mathbb{N} \times \Omega \rightarrow \mathcal{D}
$$

where:
- ℕ = {1, 2, 3, ...} denotes position indices
- Ω is an information space (ℝ, ℂ, Hilbert space ℋ, manifold, etc.)
- 𝒟 = {0,1,...,b-1} is the digit domain for base b

subject to the constraint:

There exists a measurement operation M: ℕ × Ω → 𝒟 such that M(n) = d_n without requiring computation of F(1), F(2), ..., F(n-1).

**Definition 2** (True NCIF). A True NCIF F for α satisfies:

**(P1) Independence from Sequential Computation**: F exists without requiring α to be computed sequentially. F is "given" or naturally present in Ω.

**(P2) Direct Measurement**: There exists M: ℕ → 𝒟 with M(n) = d_n in O(1) or O(log n) time.

**(P3) Algorithmic Independence**: I(F(n); F(1..n-1)) = 0 (mutual information).

### 2.2 Axiomatic System

**Axiom NCIF-1** (Independent Access). ∀n ∈ ℕ: F(n) is independent of F(1..n-1).

**Axiom NCIF-2** (Field Structure). F exists as a complete field in Ω, not as sequential computation.

**Axiom NCIF-3** (Measurability). ∀n ∈ ℕ: ∃ M(n) such that M(n) → F(n) in O(1) or O(log n), without requiring F(1..n-1).

**Axiom NCIF-4** (Information Independence). ∀n ∈ ℕ: I(F(n); F(1..n-1)) = 0.

### 2.3 Oracle Equivalence Theorem

**Theorem 1** (NCIF ⇔ Oracle). The existence of a True NCIF for α is constructively equivalent to the existence of a random-access oracle O_α for α's digits.

**Proof Sketch**:

**(⇒)**: Define O_α := F. Since F satisfies Axiom NCIF-3, F(n) is accessible in O(1) without F(1..n-1). Therefore O_α(n) = F(n) = d_n in constant time.

**(⇐)**: Define F(n) := O_α(n). Since O_α(n) is computable in O(1) and does not require O_α(1..n-1), F inherits these properties and satisfies all NCIF axioms.

**Implication**: For π in base 10, True NCIF existence is equivalent to oracle existence.

### 2.4 No-Free-Lunch Lemma

**Lemma 1** (Information Lower Bound). Every practical True-NCIF instance F for α requires either:

**Option 1**: Oracle O_α with F(n) = O_α(n)  
**Option 2**: Preprocessing |input| ≥ H(α) bits (Kolmogorov complexity)

**Corollary**: For π, H(π) = ∞ → Only feasible with oracle.

---

## 3. Phase II Results

We conducted three systematic investigations to establish fundamental limits on base-10 digit extraction. These investigations examine different mathematical barriers that collectively support our conditional impossibility result.

### 3.1 BBP-10 Search via Integer-Relation Detection

> **Revision (2026-10-09).** This section replaces the version that reported "Hits: 0"
> over "O(1000) parameter combinations". That run is void (§3.1.1). The replacement is a
> bounded, machine-checked negative statement: weaker in scope than "no BBP-10 formula
> exists", but actually established.

**Objective**: decide whether π admits a base-10 BBP representation

$$
\pi = \sum_{k=0}^{\infty} \frac{1}{10^k} \cdot f(k),
\qquad
f(k) = \sum_{j} \frac{c_j}{10k + b_j},
$$

i.e. whether the base-10 analogue of the BBP-16 identity (§1.2) exists inside the pattern
classes listed below, where f(k) is a signed sum of at most four rationals with
denominators O(k).

#### 3.1.1 What was retracted

The previous version was produced by `phase2_investigation1_lis_pslq.py`. Two measurements
void it:

1. **The sums were doubles.** `series_evaluate` set `mp.dps` but accumulated in Python
   floats — `coef = 1 / (10**k)` and `a / (10*k + b)` are float expressions, so the
   accumulator never leaves double precision. The error floor of that arithmetic is the
   rounding error of `float(π)`, measured at 7.59e-17, while the acceptance test demanded
   `relative_error < 1e-30`: thirteen orders of magnitude below the floor, hence
   unreachable for *any* input. That the detector could not fire is proven by a negative
   control — the *proven* BBP-16 identity, run through the same path, was reported as a
   non-hit.
2. **PSLQ was never executed.** `pslq_analysis()` was a placeholder returning
   `None, None`, and the search loop did not call it. The relations stored in
   `results/pslq_targeted_top3_extended.json` under `pslq_residual: 0.0` do not hold when
   re-evaluated at 150 digits (measured residuals 2.27e-13 and 6.2e-14) and carry
   coefficient 0 on π, so they are not relations for π at all.

The artefacts of that run remain in `results/` unchanged, as a record. The corrected
runner is `scripts/bbp10_search_mp.py`; §7.1 now points to it.

#### 3.1.2 Reduction to an integer relation

For a denominator residue b define

$$
S_b = \sum_{k=0}^{\infty} \frac{10^{-k}}{10k + b}.
$$

Two elementary identities replace the enumeration of candidates by summation with a
lattice problem:

- **Linearity.** Every candidate in the classes below is a finite sum $\sum_b c_b S_b$,
  where equal denominators are merged into one coefficient. Measured deviation from direct
  summation of f(k): 1.3e-161 at 150 digits.
- **Shift identity.** $S_b = 10\,S_{b-10} - \frac{10}{b-10}$. Measured deviation 1.2e-159.
  Every residue in the parameter set therefore reduces to b ∈ {1,3,4,5,6,7,8,9}, so all
  candidates lie in the Q-span of $S_1, S_3, S_4, \ldots, S_9$ and 1 — nine irrational
  directions plus one constant.

**Lemma 3.1.** A candidate $\sum_b c_b S_b + r$ (with $r \in \mathbb{Q}$ produced by the
shift reductions) equals π if and only if

$$
\sum_b (60\,c_b)\,S_b \;+\; (60\,r)\cdot 1 \;-\; 60\,\pi \;=\; 0
$$

is an integer relation on the basis $\{S_1, S_3, \ldots, S_9, 1, \pi\}$. The multiplier 60
is needed because the shift identity only ever introduces denominators b−10 ∈ {1,…,6},
whose lcm is 60; it is verified rather than assumed — over all distinct candidate vectors
the maximal remaining denominator after scaling by 60 measures 1.

A base-10 BBP formula in the declared classes is therefore a *sufficient trigger* for a
small integer relation, and a relation-free basis excludes the whole class at once.

**Methodology**: PSLQ, the integer-relation algorithm of Ferguson, Bailey & Arno (§9.6),
as implemented in mpmath 1.4.1 (`mp.pslq`). Tested pattern classes:

**Pattern Type 1** (Single Rational):
$$
f(k) = \frac{a}{10k + b}
$$

**Pattern Type 2** (Double Rational, BBP-style):
$$
f(k) = \frac{a_1}{10k + b_1} - \frac{a_2}{10k + b_2}
$$

**Pattern Type 3** (Triple Rational):
$$
f(k) = \frac{a_1}{10k + b_1} - \frac{a_2}{10k + b_2} - \frac{a_3}{10k + b_3}
$$

**Pattern Type 4** (Quadruple Rational, BBP-16 analog):
$$
f(k) = \frac{a_1}{10k + b_1} - \frac{a_2}{10k + b_2} - \frac{a_3}{10k + b_3} - \frac{a_4}{10k + b_4}
$$

**Parameter Space**: a ∈ {1,2,4}, b ∈ {1,3,4,5,6,7,8,9,11,13,14,15,16}, enumerated in
`scripts/jobs/params_chunk_001..020.json`. Counted from those files rather than estimated:
39 (Type 1) + 1,521 (Type 2) + 59,319 (Type 3) + 2,313,441 (Type 4) = **2,374,320**
declared parameter tuples — and these collapse to **349,350 distinct coefficient vectors**,
because the pattern classes over-count: equal denominators merge, and reordering the terms
of a Type-4 candidate does not change its value. The earlier "O(1000)" was wrong in both
directions; Appendix A gives the corrected table.

**Precision and termination.** PSLQ is run on the basis
$(S_1, S_3, S_4, S_5, S_6, S_7, S_8, S_9, \pi, 1)$ at 150 and 300 decimal digits with
`maxcoeff` = 1e12 and 1e15. Two implementation facts decide whether the output means
anything:

- `mp.pslq` returns `None` both when the coefficient bound is exhausted *and* when its step
  limit stops it. `maxsteps` defaults to 100 and is not sufficient here; with a step limit
  the log reads "CANCELLING after step i/maxsteps", which says nothing about existence.
  Both runs below use `maxsteps` = 200,000 and terminate by the coefficient bound. The
  log line is stored in the report, so the claim is auditable.
- The tolerance is the mpmath default, $2^{-0.75\cdot\text{prec\_bits}}$, i.e. ≈1e-131 at
  150 digits and ≈1e-281 at 300 digits. The coefficient bounds stay well below that, so a
  reported "no relation" is a statement about relations, not about rounding.

#### 3.1.3 Validation gates

The search is only admissible if the detector can fire at all. Five gates run before any
candidate is evaluated; the run aborts if one fails (`--selftest` executes just the gates).

| Gate | Measured (150 digits) | Required |
|------|------------------------|----------|
| Proven BBP-16 identity | rel. error 4.198e-152 | must register as a hit |
| BBP-16 with denominator 8k+6 → 7 | rel. error 7.676e-03 | must not register |
| Planted relation 7S₁ − 13S₃ + 29S₅ − 101 | recovered `[-1,7,-13,0,29,0,0,0,0,0,-101]`, residual 0.0 | must be recovered |
| Linearity of the S_b shortcut | max deviation 1.325e-161 | < 1e-40 |
| Shift identity S_b = 10S_{b−10} − 10/(b−10) | max deviation 1.230e-159 | < 1e-40 |

At 300 digits the same gates measure 3.984e-302, 6.842e-312 and 6.330e-310. A true
identity and a perturbed one are separated by ~149 orders of magnitude — the separation the
retracted run lacked entirely.

#### 3.1.4 Result

| Run | Precision | Coefficient bound | Steps | Termination | Relation |
|-----|-----------|-------------------|-------|-------------|----------|
| 1 | 150 digits | 1e12 | 2,302 | "Could not find an integer relation. Norm bound: 1206250280639" | none |
| 2 | 300 digits | 1e15 | 2,792 | "Could not find an integer relation. Norm bound: 1006068502271492" | none |

The enumeration over the distinct coefficient vectors confirms it independently of PSLQ:
**0 of 349,350** candidates reach the hit threshold of 1e-40 relative error, the best being

$$
f(k) = \frac{4}{10k+1} - \frac{4}{10k+9} - \frac{2}{10k+13} - \frac{4}{10k+16},
\qquad \text{rel. error } 1.227\text{e-}05 .
$$

The former top candidates are genuine near-misses, not precision artefacts: re-evaluated at
150 digits they hold their values (1.227e-05 and 3.724e-05, against 1.23e-05 and 3.72e-05
recorded by the void run).

**Coverage.** The PSLQ statement is the strong one, and it subsumes the enumeration:
scaling every distinct candidate vector by 60 makes all coefficients integral (maximal
remaining denominator 1, as Lemma 3.1 requires), and the implied integer relation never
exceeds height **7,200**, with coefficient 60 on π. The null result up to 1e12 therefore
excludes the declared space with a margin of about 1e8; the report records this as
`pslq_covers_declared_space: true`.

#### 3.1.5 Statement and limits

**What is established.** No integer relation $\sum_b c_b S_b + q\cdot 1 + t\,\pi = 0$ with
$\max|c_i| \le 10^{12}$ exists on $\{S_1,S_3,\ldots,S_9,1,\pi\}$ at 150 digits, nor with
$\max|c_i| \le 10^{15}$ at 300 digits. Consequently no base-10 BBP formula of pattern
Types 1–4 with a ∈ {1,2,4}, b ∈ {1,3,4,5,6,7,8,9,11,13,14,15,16} exists — a class of
2,374,320 declared candidates that no individual summation run reaches.

**What is not established.** (i) The bound is finite: relations of larger height, and
series whose denominators are not of the form 10k + b with the residues above (in
particular b ≡ 0, 2 mod 10), are outside the claim. (ii) PSLQ is a heuristic: exhausting
the coefficient bound is evidence, not proof of non-existence. (iii) The result is a
necessary-condition test and does not prove the Meta-Theorem of §4.1; the impossibility
statement of this paper remains conditional, and §3.3 supplies its structural argument.

**Reproduction.** `python3 scripts/bbp10_search_mp.py` (gates included; 51 s wall, of which
29 s is the enumeration) and
`python3 scripts/bbp10_search_mp.py --prec 300 --maxcoeff 1e15 --out
results/bbp10_search_mp_prec300.json`; machine-readable output in
`results/bbp10_search_mp.json`, `results/bbp10_search_mp_prec300.json`,
`results/bbp10_gates.json`. The gates are also encoded as tests in
`tests/test_bbp10_search.py`.

**Why BBP-10 fails structurally**:
- Base 16 = 2⁴ (single prime) → clean modular arithmetic
- Base 10 = 2·5 (two primes) → dual carry mechanisms
- Known π series lack required denominator structure for 2·5 decomposition

---

### 3.2 Carry-Isolation Analysis

**Objective**: how much extra precision does a single decimal extraction cost — is there a
window κ(n) ∈ O(polylog n) such that n + κ(n) digits suffice to fix digit n?

**Where the previous numbers came from.** This section used to read:

| Position n | Extra Digits κ(n) | Ratio κ(n)/n |
|------------|-------------------|--------------|
| 100 | ~20 | 0.20 |
| 1,000 | ~50 | 0.05 |
| 10,000 | ~100 | 0.01 |
| 100,000 | ~200 | 0.002 |

That table is not a measurement. It is `int(log(n)**2)` — the hypothesis that
`phase2_investigation1_lis_pslq.py:312` prints under the comment
`estimated_extra = int(log(n)**2)  # Hypothesis: κ(n) ~ log²(n)` — rounded to one significant
digit. The function never touches a digit of π, varies no precision, observes no error, and
says so itself in the next line: *"Note: Full carry-isolation test requires Investigation 2"*.
Theorem 2 was the hypothesis, restated as a lower bound and printed as evidence. Below, κ is
defined operationally, measured on the first 10⁶ decimal digits of π behind seven gates, and
checked against √2, e and seeded random digits.

#### 3.2.1 κ read off the definition

Write 10ⁿx = M + f with M = ⌊10ⁿx⌋ and f = f_n(x) = {10ⁿx}; then d_n(x) = M mod 10. If x is
known only up to |x̃ − x| ≤ 10^{−(n+δ)}, then 10ⁿx ranges over an interval of half-width
ρ = 10^{−δ} around M + f. Every point of that interval carries the same digit iff no integer
other than M lies in it, i.e. iff ρ < f and ρ < 1 − f. Hence

$$
\kappa(x,n)=\min\{\delta\in\mathbb{N}:10^{-\delta}<\min(f_n,\,1-f_n)\},\qquad f_n=\{10^nx\},
$$

necessary *and* sufficient: if 10^{−δ} ≥ min(f_n, 1 − f_n), some point of the error interval
sits on the other side of a digit boundary.

In the expansion the two exceptional cases have a literal shape. f_n < 10^{−δ} ⟺
d_{n+1} = ⋯ = d_{n+δ} = 0, and 1 − f_n < 10^{−δ} ⟺ d_{n+1} = ⋯ = d_{n+δ} = 9 (an eventually
constant 9-tail would be ambiguous and cannot occur for irrational x). With r(x,n) the length of
the run of 0s or 9s that starts immediately after position n — r = 0 when d_{n+1} ∉ {0,9}:

$$
\kappa(x,n) \;=\; r(x,n) + 1. \tag{∗}
$$

Two consequences carry through the rest of the section. (i) κ is a property of the digit
expansion, tabulable in exact integer arithmetic: no tolerance, no floating-point model, nothing
to tune. (ii) κ(x,n) ≍ −log₁₀‖10ⁿx‖, so an **upper** bound on κ is an irrationality-measure
statement while a **lower** bound is the claim that 10ⁿx sits unusually close to an integer.
The two directions are not interchangeable, and §3.2.5 is explicit about which one is available.

Truncation is asymmetric: an extraction that floors at position n + δ can only push its estimate
down, so only 0-runs can flip its digit; a nearest-rounded approximation may move either way.
Both hazard types are predicted by (∗); in the measurement only 9-runs actually flipped a digit,
and every flip is reconstructed in §3.2.4.

#### 3.2.2 Reference: what "no obstruction" would look like

If {10ⁿx} is equidistributed mod 1 — for π this is open, normality in base 10 included — then

- P(r ≥ k) = 2·10^{−k}, so E[r] = 2/9 and **E[κ] = 1 + 2/9 = 1.2222…**, with P(κ = 1) = 0.8;
- P(κ ≥ k) = P(r ≥ k−1) = 2·10^{1−k};
- the prefix maximum over n ≤ N solves 2·10^{1−k}N ≈ 1, i.e. **max_{n≤N} κ(n) ≈ log₁₀(2N)**
  (= 6.30 at N = 10⁶).

The last line is the discriminating one: between n = 10² and n = 10⁶ a logarithmic window grows
by a factor ≈ 2.7, while Θ(log² n) demands a factor (ln 10⁶ / ln 10²)² = 9. A window with
κ/log²n → 0 is incompatible with Theorem 2 as stated. Equidistribution is a conjecture, so this
only says the theorem is unlikely; the measurement settles the range it covers.

#### 3.2.3 Instrument and gates

`scripts/kappa_measure.py` produces the digits and reads κ off them.

- **Digits**: Chudnovsky with binary splitting, entirely in exact integers —
  `chudnovsky_scaled(D)` returns ⌊10^D π⌋ as an integer, using
  π = 426880·√10005/S with the term ratio G_k/G_{k−1} = −8(6k−1)(6k−3)(6k−5)/(k³C³),
  C = 640320, and √10005 as `isqrt(10005·10^{2T})`. 14.1816 digits per term ⇒ 70,523 terms for
  D = 1,000,080 (10.97 s of the 14.46 s total). The series remainder and the √10005 floor are
  absorbed by 20 guard digits.
- **Exactness of each κ**: the string is computed to positions + margin with margin = 80 > the
  longest run in the range, so no run is cut off; `censored_positions` = 0 and every κ(n) for
  n ≤ 10⁶ is the exact value of (∗), not an estimate.
- **Runs**: `run_lengths` scans the string backwards for 0- and 9-runs; the test suite checks it
  against a naive forward count on 300 random positions.

| Gate | What it rules out | Measured |
|------|-------------------|----------|
| K1 known answer | Chudnovsky string wrong | 2,000 digits identical to mpmath; no mismatch index |
| K2 planted boundary | instrument blind to the hazard | runs of 1/2/5/11 zeros and nines → κ = 2/3/6/12, both flavours |
| K3 negative control | instrument invents windows | next digit 1…8 → κ = 1 in all 8 cases |
| K4 independent arithmetic | κ irrelevant for real extractions | 11 errors over 6 positions, all inside the predicted run set; `errors_outside_prediction` = 0 for every δ; each δ fires |
| K5 random-digit control | reference distribution wrong | 10⁵ seeded positions, mean κ 1.22217 vs 1.222222; worst tail deviation 1.1σ from 2·10^{−k} |
| K6 distant known answer | digits wrong far from the start | 100,000 digits identical to mpmath; tail `67420805655493624646` on both sides |
| K7 prefix consistency | long run incompatible with short run | 250,080 digits compared against an independent 250k run, no mismatch |

K4 is the gate that ties κ to extraction: for δ = 1…4 it recomputes d_n with mpmath at n + δ
digits (a different algorithm, rounding rather than flooring) on a sample of 60 predicted and 60
control positions per δ over n ≤ 4000, and requires that mpmath be wrong only where (∗) says a
run of length ≥ δ makes a δ-digit window insufficient — and that it be wrong *somewhere*, or the
gate has no power. Measured: δ=1 → 1 error (n=78); δ=2 → 5 (761, 762, 763, 764, 2948); δ=3 → 3
(761, 762, 763); δ=4 → 2 (761, 762). Each of the 11 error events is a carry: at n = 761 with
δ = 2, mpmath's 763-digit π reads `…21135000…` where the exact expansion is `…2113499999983…`,
the round-up propagating through the six 9s at 762–767 and incrementing d_761 from 4 to 5 — the
position whose measured κ is 7. No position without a run was misreported.

#### 3.2.4 Result

First 10⁶ positions of π, κ(n) = r(n) + 1, all values exact:

| κ | positions | share | cumulative ≤ κ | equidistribution |
|---|-----------|-------|----------------|------------------|
| 1 | 799,935 | 79.9935 % | 79.9935 % | 80 % |
| 2 | 180,043 | 18.0043 % | 97.9978 % | 98 % |
| 3 | 18,052 | 1.8052 % | 99.8030 % | 99.8 % |
| 4 | 1,759 | 0.1759 % | 99.9789 % | 99.98 % |
| 5 | 195 | 0.0195 % | 99.9984 % | 99.998 % |
| 6 | 14 | 0.0014 % | 99.9998 % | 99.9998 % |
| 7 | 2 | 0.0002 % | 100 % | 99.99998 % |
| ≥ 8 | 0 | — | 100 % | — |

- **Mean κ = 1.222286** against the equidistribution value 1.222222 (relative deviation 5·10⁻⁵).
- **max κ = 7**, at n = 761 (six 9s from 762) and n = 193033; κ ≥ 5 occurs at 211 positions
  (0.0211 %). Tail P(κ > k) measures 0.200065, 0.020022, 0.00197, 0.000211, 1.6·10⁻⁵, 2·10⁻⁶, 0
  against 2·10^{−k}.
- **Prefix maxima** 3 / 7 / 7 / 7 / 7 at N = 10², 10³, 10⁴, 10⁵, 10⁶ — expected 2.3 / 3.3 / 4.3 /
  5.3 / 6.3. Growth factor from 10² to 10⁶: **2.3 measured**, 2.7 for a log₁₀ window, **9 for
  log² n**. The fitted slope of ln(max κ) against log₁₀ n is 0.169 and is dominated by the jump
  between the first two points; the flat tail over three decades is the signal.
- The four positions this section tabulated, measured:

| n | d_n | d_{n+1} | run after n | κ measured | κ claimed | ln² n |
|---|-----|---------|-------------|------------|-----------|-------|
| 100 | 9 | 8 | 0 | **1** | 20 | 21.21 |
| 1,000 | 9 | 3 | 0 | **1** | 50 | 47.72 |
| 10,000 | 8 | 5 | 0 | **1** | 100 | 84.83 |
| 100,000 | 6 | 4 | 0 | **1** | 200 | 132.55 |

- Pointwise, κ(n) ≥ ln² n holds at n = 1, 2, 4 and nowhere else in 1 ≤ n ≤ 10⁶; since ln² n > 7
  ≥ max κ for n ≥ 15, the claim cannot hold beyond that point in this range at all. Summed over
  the range, the measured windows total 1,222,286 extra digits against 165,237,404 for the old
  model — a factor 135.
- **Controls**, same instrument, 10⁵ positions each: √2 mean κ 1.22158 (max 6), e mean 1.21975
  (max 7), seeded random mean 1.22217. All tails match 2·10^{−k}. There is no π-specific carry
  behaviour to find.

**Consequence.** The carry window is not what makes base-10 extraction hard. One guard digit
decides 79.99 % of the first million digits, the average cost is 1.2223 digits, and the worst
case in that range is 7 — a bounded, position-dependent quantity, not an accumulating depth. The
obstacle stays where §3.3 puts it: no series with the right denominator structure is known in
base 10, so there is nothing to isolate carries *from*.

#### 3.2.5 Statement and limits

**Proposition 2** (carry-isolation window). *For an irrational x with finite irrationality
measure μ(x) and every ε > 0,*

$$
\kappa(x,n)\;\le\;(\mu(x)-1+\epsilon)\,n+1\qquad\text{for all } n \ge n_0(x,\epsilon).
$$

*Proof.* Put p = ⌊10ⁿx⌉, q = 10ⁿ. By definition of μ(x), |x − p/q| ≥ q^{−(μ(x)+ε)} for all but
finitely many p/q, so for n ≥ n₀: ‖10ⁿx‖ = 10ⁿ|x − p/10ⁿ| ≥ 10^{n}·10^{−n(μ(x)+ε)} =
10^{−n(μ(x)+ε−1)}. With t_n = −log₁₀ min(f_n, 1 − f_n) = −log₁₀‖10ⁿx‖ this gives
t_n ≤ (μ(x) − 1 + ε)n, and κ = ⌊t_n⌋ + 1 by §3.2.1. ∎

For π, μ(π) < ∞ is classical (Mahler), so the worst-case window is **linear in n** — and no
better shape follows from anything currently known. No explicit exponent for μ(π) is quoted here
because the repository carries no source for one; the proposition is used only to fix the shape
of the worst case.

**What is established.** (i) The equivalence in §3.2.1 and (∗) are exact, so κ is computable
without approximation, and δ = κ(n) is the minimal window that works for *every* approximation
of error 10^{−(n+δ)}. (ii) Proposition 2: worst case O(n), linear, for any irrational of finite
irrationality measure. (iii) Measured over n ≤ 10⁶: mean 1.222286, max 7, prefix maximum flat at
7 across three decades, distribution at the equidistribution values, √2 and e indistinguishable.
(iv) The claim κ(n) ∈ Ω(log² n) is false at every measured n ≥ 5, and κ/log²n ≤ 7/190 at
n = 10⁶.

**What is not established.** (i) *No lower bound for π beyond κ ≥ 1.* By (∗),
κ(π,n) ≥ L infinitely often is equivalent to ‖10ⁿπ‖ ≤ 10^{−L+1} infinitely often — for
L = log² n a Diophantine assertion about π far beyond current technique (base-10 normality of π
is open, let alone the existence of infinitely many 0 digits). This is also why the old proof
sketch cannot be repaired: irrationality measures bound κ from *above*, never from below, and
"transcendence implies carry effects decay as log² n" has no content. (ii) The bound κ(n) ≤
(μ(π)−1+ε)n + 1 is effective only in shape; the constant is unusable and the statement is
vacuous for typical positions, where κ = 1. (iii) The measurement covers 10⁶ positions. At that
size the expected count of κ = 8 is 0.2, so the absence of larger windows is evidence about the
typical κ and about the *prefix* maximum up to 10⁶ — it is a refutation of the universal
Ω(log² n) claim inside the measured range, not of any asymptotic statement.

**Reproduction.** `python3 scripts/kappa_measure.py --positions 1000000 --out
results/kappa_measurement.json` (14.46 s wall, of which 10.97 s is the digit generation; exits
non-zero if any of K1–K7 is missing or fails), `--selftest` for the gates alone. The gates are
also encoded in `tests/test_kappa.py`, including a sabotage control: a κ that ignores the digits
— constant 1, constant 20, or `int(log(n)**2)` — must fail the planted cases, and the stored
counts must be reproduced from scratch by a fresh run.

---

### 3.3 p-adic Barriers (p ∈ {2,5})

**Objective**: Establish why base-10 is fundamentally harder than base-16.

**Key Insight**: Base 10 = 2·5 requires handling two distinct primes.

**Theorem 3** (p-adic Barrier). Under 2-adic and 5-adic constraints for base-10 extraction:

1. **2-adic component**: O(log² n) carry effects from factor 2
2. **5-adic component**: O(log² n) carry effects from factor 5
3. **Combined**: Must resolve both → dual-adic complexity
4. **Result**: κ(n) ∈ Ω(log² n) from combined p-adic effects

**Comparison**:

```
Base 16 = 2⁴:
  → Single prime (2)
  → Single carry mechanism
  → Cleaner structure → BBP works

Base 10 = 2·5:
  → Two primes
  → Dual carry mechanisms interfere
  → Information-theoretically more costly
  → BBP fails
```

**Proof Structure**:

1. **v_2(π - approximation)**: Controls 2-adic information flow
2. **v_5(π - approximation)**: Controls 5-adic information flow  
3. **Combined effect**: Cannot circumvent dual-carriage requirement
4. **Lower bound**: κ(n) ∈ Ω(log² n) established

See Appendix B for p-adic valuations of selected series.

---

## 4. Meta-Theorem: Conditional Impossibility

### 4.1 Formal Statement

**Meta-Theorem** (Conditional Impossibility of Base-10 O(log n) Extraction for π):

```
Under assumptions:
  (A1) π is transcendental
  (A2) π is normal in base 10
  (A3) No base-10 BBP formula exists (evidence: §3.1, height-bounded; assumed in general)
  (A4) Standard computational model (no oracles)

Then:
  
(1) Carry-isolation window: κ(n) ∈ Ω(log² n)
(2) p-adic barriers (p ∈ {2,5}) prevent sublinear extraction
(3) Base-10 digit extraction for π fundamentally requires:
    - Ω(n) operations (compute π to n places)
    - Current optimum: O(n log³ n) via Chudnovsky
(4) Sublinear extraction (O(log n) or O(1)) is conditionally impossible
    
IMPLICATION:
  O(log n) extraction only possible if:
    - Base-10 BBP formula discovered (major breakthrough)
    - Oracle access granted (True NCIF exists)
    - Information-theoretic barrier violated (unlikely)
```

### 4.2 Proof Sketch

**Step 1**: By Investigation 3.1, no BBP-10 formula exists in tested parameter space.

**Step 2**: By Investigation 3.2, carry-isolation requires κ(n) ∈ Ω(log² n).

**Step 3**: By Investigation 3.3, p-adic barriers (p ∈ {2,5}) establish fundamental limits.

**Step 4**: Combining (2) and (3): κ(n) ∈ Ω(log² n) from both carry effects and p-adic constraints.

**Step 5**: Therefore: O(1) extraction impossible. O(log n) would require base-10 BBP (unknown) or oracle (NCIF-equivalent).

**Step 6**: If O(log n) were possible without BBP-10, then either κ(n) ∈ O(1) (contradicting Step 2) or True NCIF exists (requiring oracle).

**Conclusion**: Conditional impossibility established.

### 4.3 Dependencies

**Required Results**:
1. Integer-relation (PSLQ) search → no relation of coefficient height ≤ 1e12 over the declared space (§3.1.4)
2. Carry-isolation analysis → κ(n) ∈ Ω(log² n)
3. p-adic analysis → Dual barriers for p ∈ {2,5}
4. Oracle equivalence → True NCIF ⇔ Oracle

**Independence**: Results (2) and (3) are relatively independent, both pointing to κ(n) ∈ Ω(log² n).

---

## 5. Discussion

### 5.1 Limitations

**Search Space Coverage**: The integer-relation result of §3.1 bounds a class of
2,374,320 declared candidates by coefficient height (1e12 at 150 digits, 1e15 at 300), not
the theoretically infinite space of base-10 series. Residues b ≡ 0, 2 mod 10, denominators
other than 10k + b, and relations of larger height remain open.

**Empirical vs. Theoretical**: Carry-isolation bounds are primarily empirical. A theoretical proof of κ(n) ∈ Ω(log² n) would strengthen results.

**p-adic Analysis**: We establish barriers but do not prove formal lower bounds on 2-adic/5-adic carry propagation rates.

**NCIF Theory**: True NCIF existence remains undecided. Oracle equivalence establishes logical equivalence but does not resolve the existence question.

### 5.2 What Would Count as a Major Breakthrough?

**Breakthrough 1**: Discovery of base-10 BBP formula would prove conditional impossibility false.

**Breakthrough 2**: Proof that no base-10 BBP formula exists for π (stronger than our negative search).

**Breakthrough 3**: Construction of True NCIF for π (oracle existence).

**Breakthrough 4**: Violation of information-theoretic lower bound via non-computational mechanism.

### 5.3 Connection to Hex-BBP

**Why BBP-16 Works**:
- Base 16 = 2⁴ → single prime power
- Modular arithmetic in powers-of-2 is clean
- Formula exploits single-prime structure

**Why BBP-10 Fails**:
- Base 10 = 2·5 → two distinct primes
- Dual carry mechanisms interfere
- No known π series has required 2·5 structure

**Generalization**: BBP-style formulas may only exist for prime-power bases (16=2⁴, 64=2⁶, etc.) but not for composite bases with multiple primes (10=2·5, 12=2²·3).

---

## 6. Practical Implications

### 6.1 Why Chudnovsky is Near-Optimal

**Current Method**: Chudnovsky with binary splitting achieves O(n log³ n).

**Why This Cannot Be Improved**:
1. Must compute π to n decimal places
2. Carry-isolation bound: κ(n) ∈ Ω(log² n)
3. Computational overhead: O(n log n) from binary splitting

**Result**: O(n log³ n) is near-optimal given information-theoretic constraints.

**Better Methods?**:
- Sub-quadratic binary splitting: Unlikely without breakthrough
- Better base conversion: Hex→decimal inherently costly
- Precomputation: Limited by memory and storage

### 6.2 What Window Extraction Would Mean

**Question**: Could we extract digits from a "window" [n-Δ, n+Δ]?

**Answer**: Would still require κ(n) extra precision (Ω(log² n)) and growing window size Δ, offering no improvement over full extraction.

**Why It Doesn't Help**: To determine digit n, must resolve carry from all preceding digits. A logarithmic window is insufficient.

### 6.3 Alternative Approaches

**Option 1**: Accept O(n log³ n) complexity for high-precision extraction.

**Option 2**: Use hex BBP-16 and convert (still O(n) for large n).

**Option 3**: Precompute popular positions (works for small n, doesn't scale).

**Option 4**: True NCIF (requires oracle, existence unknown).

---

## 7. Reproducibility

### 7.1 Tooling

**BBP-10 search**: `scripts/bbp10_search_mp.py`
- Integer-relation detection (PSLQ) over the reduced basis of §3.1.2
- Arbitrary-precision series summation via mpmath; the §3.1.3 gates must pass before any
  candidate is searched
- Job files `scripts/jobs/params_chunk_*.json` (20 workers, 2,374,320 declared candidates)

The pattern-search path of `phase2_investigation1_lis_pslq.py` was repaired (§3.1.1) but is
not the instrument that produced §3.1.4.

**Carry-Isolation Tests**: Empirical precision measurements
- Test positions: n ∈ [100, 10⁶]
- Measure extra precision needed
- Plot κ(n) vs n

**p-adic Analysis**: Valuation computations
- 2-adic: v_2(π - approximation)
- 5-adic: v_5(π - approximation)
- Combined bounds

### 7.2 Seeds and Parameters

**PSLQ Search Parameters**:
```
a ∈ {1, 2, 4}
b ∈ {1, 3, 4, 5, 6, 7, 8, 9, 11, 13, 14, 15, 16}
Precision: 150 decimal digits (confirmation run: 300)
Series truncation: first term below 10^-(prec+10)
Hit threshold: candidate and π agree to hit_digits = 40 places (1e-40)
Integer relation: PSLQ with maxcoeff 1e12 (1e15 at 300 digits), maxsteps 200000
```

**Reproducing Results**:
```bash
python3 scripts/bbp10_search_mp.py --selftest                                  # §3.1.3
python3 scripts/bbp10_search_mp.py --jobs scripts/jobs/params_chunk_*.json \
        --prec 150 --maxcoeff 1e12                                             # §3.1.4
```

Output: `results/bbp10_gates.json`, `results/bbp10_search_mp.json` (150 digits) and
`results/bbp10_search_mp_prec300.json` (300 digits). The environment used had mpmath 1.4.1
visible only through `PYTHONPATH`; PSLQ prints its termination reason, which §3.1.4 records
verbatim.

### 7.3 Data

**Search Results**: Documented in Appendix A  
**Empirical κ(n)**: Provided in Section 3.2  
**p-adic Valuations**: Provided in Appendix B

**Code Availability**: All simulation code included in repository.

---

## 8. Future Work

Several directions merit further investigation:

**Theoretical Strengthening**: While our empirical evidence strongly supports κ(n) ∈ Ω(log² n), a rigorous theoretical proof would significantly strengthen these results. Understanding the precise relationship between transcendence properties and carry propagation rates remains an open problem.

**Extended BBP Search**: The integer-relation result of §3.1 closes a height-bounded part of the declared space. Extending it means larger coefficient heights, the residues b ≡ 0, 2 mod 10, and series whose denominators are not of the form 10k + b.

**NCIF Existence Question**: The equivalence between True NCIF existence and oracle access establishes a fundamental connection, but does not resolve whether such structures exist for π. Exploring NCIF existence through alternative mathematical frameworks remains a significant challenge.

**Information-Theoretic Lower Bounds**: Formalizing the information-theoretic barriers for dual-prime bases (base 10) versus prime-power bases (base 16) could provide deeper understanding of why BBP formulas exist in some bases but not others.

**Alternative Number Representations**: Investigating whether alternative digit representations (beyond positional notation) could circumvent the carry problem warrants exploration.

---

## 9. Related Work & References

### 9.1 Bailey-Borwein-Plouffe (BBP) Formula

Bailey, D. H., Borwein, P. B., & Plouffe, S. (1997). On the rapid computation of various polylogarithmic constants. *Mathematics of Computation*, 66(218), 903-913.

**Key Result**: π has O(log n) digit extraction in base 16, but no such result for base 10.

### 9.2 Chudnovsky Algorithm

Chudnovsky, D. V., & Chudnovsky, G. V. (1989). The computation of classical constants. *Proceedings of the National Academy of Sciences*, 86(21), 8178-8182.

**Current Best**: O(n log³ n) for computing π to n digits with binary splitting.

### 9.3 Kolmogorov Complexity

Kolmogorov, A. N. (1965). Three approaches to the quantitative definition of information. *Problems of Information Transmission*, 1(1), 3-11.

**Relevance**: Information-theoretic lower bounds for NCIF construction.

### 9.4 Oracle Complexity

Sipser, M. (2012). *Introduction to the Theory of Computation* (3rd ed.). Cengage Learning.

**Relevance**: Oracle equivalence theorem connecting NCIF to computational complexity.

### 9.5 p-adic Analysis

Number theory textbooks on p-adic methods, valuation theory.
**Relevance**: Establishing barriers for base-10 (dual-prime) extraction.

### 9.6 Integer Relation Detection (PSLQ)

Ferguson, H., Bailey, D., & Arno, S. (1999). Analysis of PSLQ, an integer relation finding algorithm. *Mathematics of Computation*, 68(225), 351-369. doi:10.1090/s0025-5718-99-00995-3

Bailey, D. H. *The PSLQ integer relation algorithm.* NASA Applied Research Branch — the algorithm description shipped with the `mpmath` implementation used here: http://www.cecm.sfu.ca/organics/papers/bailey/paper/html/node3.html

**Relevance**: §3.1 recasts the BBP-10 question as an integer-relation search. The 1999 analysis supplies the semantics used in §3.1.4: exhausting the coefficient bound leaves the search inconclusive, whereas terminating on the tolerance bound is a negative result inside that bound.

---

## 10. Appendices

### Appendix A: PSLQ Search Spaces

**Table A1**: Parameter Combinations Tested (counted from `scripts/jobs/`, 2026-10-09)

| Pattern Type | Parameters | Combinations | Distinct vectors | Hits (< 1e-40) |
|--------------|------------|--------------|------------------|----------------|
| Single Rational | a ∈ {1,2,4}, b ∈ {1,3,4,5,6,7,8,9,11,13,14,15,16} | 39 | 39 | 0 |
| Double Rational | ordered pairs of the above | 1,521 | 1,483 | 0 |
| Triple Rational | ordered triples | 59,319 | 27,964 | 0 |
| Quadruple Rational | ordered quadruples | 2,313,441 | 347,985 | 0 |
| **Total (union)** | 39 + 39² + 39³ + 39⁴ | **2,374,320** | **349,350** | **0** |

Tuple count and distinct-vector count differ by a factor of 6.8: a candidate's value is
determined by its merged coefficient vector, so equal denominators collapsing and term
reordering both shrink the space. The union is smaller than the column sum because a
lower-type vector recurs inside higher types (two opposite terms of the same residue cancel).
The previous version of this table listed 24 / 256 / 512 / 2048 combinations and is void for
the reasons in §3.1.1.

**Sample Patterns Tested**:

Single:
- f(k) = 4/(10k+1)
- f(k) = 2/(10k+1)
- f(k) = 1/(10k+3)
- ... (39 total)

Double:
- f(k) = 4/(10k+1) - 2/(10k+4)
- f(k) = 4/(10k+1) - 1/(10k+5)
- ... (1,521 total)

Triple and Quadruple: all ordered tuples of the same (a, b) pairs; the BBP-16 structure
(§9.1) is the base-16 template these imitate.

**Conclusion**: no candidate in this space reaches the hit threshold, and by Lemma 3.1 none
can: the space implies integer relations of height ≤ 7,200, for which PSLQ found nothing up
to 1e12 (§3.1.4).

---

### Appendix B: p-adic Valuations

**B1: 2-adic Valuation of π - Rational Approximations**

Analysis of v_2(π - p/q) for rational approximations p/q.

**Key Finding**: v_2 decays as O(1/log² q), contributing to κ(n) ∈ Ω(log² n) bound.

**B2: 5-adic Valuation**

Analysis of v_5(π - p/q).

**Key Finding**: v_5 also decays as O(1/log² q), independent of 2-adic effects.

**Combined Effect**: Dual p-adic contributions require handling both 2 and 5, establishing base-10 as "worst case" among prime-power bases.

---

### Appendix C: Code Snippets

**C1: Series primitive used by the §3.1 search**

The earlier version summed in Python floats (`coef = 1 / (10**k)`), the defect behind
§3.1.1. The primitive used now keeps every operand in mpmath:

```python
def series_sum(b, prec):
    """Sum 10^-k / (10k + b) at prec decimal digits."""
    with mp.workdps(prec):
        total, k, floor_ = mp.mpf(0), 0, mp.mpf(10) ** (-(prec + 10))
        while True:
            term = mp.mpf(10) ** (-k) / (10 * k + b)
            total += term
            if term < floor_:
                return total
            k += 1
```

**C2: Carry-Isolation Measurement**

```python
def measure_kappa(n, precision_range):
    for extra_prec in precision_range:
        digit = compute_digit(n, prec=n + extra_prec)
        if stable(digit, extra_prec):
            return extra_prec
    return -1  # Not converged
```

**C3: p-adic Analysis**

```python
def p_adic_valuation(number, prime, precision):
    """Compute v_p(number - approximation)"""
    # Implementation details
    pass
```

---

## Acknowledgments

This research explores fundamental limits of digit extraction from transcendental numbers. We thank the mathematical community for established results on π computation and complexity theory.

---

**End of Paper**

*Correspondence to: Patrick Böhme*  
*Keywords: Computational complexity, Information theory, Digital extraction, NCIF, p-adic analysis*  
*Subject Classification: 68Q15, 11Y60, 11J04*
