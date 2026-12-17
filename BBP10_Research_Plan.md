# Research Plan: Decimal Digit Extraction for π — Search, Certification, Theory

Status: working planning document, December 2026.
Companion to `NCIF_Theory.md` §8 (Future Work — *Extended BBP Search*) and §5.2
(*What Would Count as a Major Breakthrough?*). Section references are pointers;
this file does not modify the paper.

## 0. Goal and the two distinct targets

The overarching goal: compute an arbitrary decimal digit of π at position `n`
(from 10^12 up to 10^(10^12) and beyond) in under 10 seconds. Two targets are
routinely conflated and must be kept apart:

1. **Random access (BBP-type).** A formula that yields digit `n` without
   computing digits `1..n−1`. Base 16 has one (BBP-16); base 10 has no known
   formula. Note the ceiling: even a hypothetical BBP-10 formula is *linear*
   in the position — measured for BBP-16 in pure Python: 10^4 → 0.04 s,
   10^6 → 5.5 s, 10^12 → roughly 63 days. A base-10 discovery would be a
   qualitative breakthrough (random access where none exists), not a 10-second
   answer at 10^20.
2. **O(log n) extraction.** Digit `n` in polylogarithmic time. The NCIF
   meta-theorem (§4) states this is conditionally impossible for base 10;
   breaking it requires Breakthrough 1, 3 or 4 of §5.2.

Everything below serves one of these two, or the negative result that closes
them off.

## 1. Established ground (do not re-litigate)

- **§3.1 (measured, gated).** PSLQ finds no integer relation among
  {S_1, S_3..S_9, π, 1} up to coefficient height 10^15 at 300 digits; the
  declared job space (2,374,320 jobs / 349,350 distinct vectors) is covered by
  that test with implied relation height ≤ 7,200 — a ~10^8 margin. The old
  float-based search is discarded (its hit threshold was below double-precision
  rounding and unsatisfiable); only `scripts/bbp10_search_mp.py` results count
  as evidence.
- **§3.2 (measured).** κ mean 1.222286, max 7 over 10^6 positions; the carry
  chain does not blow up in practice — but no lower bound is known (§8,
  *Precision premise*).
- **§3.3 (structural).** ℤ/10ℤ ≅ ℤ/2ℤ × ℤ/5ℤ; the BBP-16 mechanism relies on
  16 = 2^4 being a prime power. No known π series carries the required 2·5
  structure (§5.3).
- **Records.** Every computed record (314 trillion digits, Dec 2025) is a
  *prefix* computation (Chudnovsky / y-cruncher). There is no random-access
  base-10 record because there is no such algorithm.

## 2. Why mixing existing algorithms cannot cross the barrier

Stated once, honestly, because it frames the whole program:

- Composition of prefix algorithms stays prefix: any pipeline that evaluates π
  to `n` digits before extracting digit `n` inherits Ω(n) work.
- BBP does not accelerate prefixes; it *replaces* them with an O(n)-term sum.
  Its cost is linear in the position, and the constants are not the issue.
- The barrier is arithmetic — the carry structure of ℤ/10ℤ and the two-prime
  base — not a shortage of engineering. Mixing known ingredients does not
  change residue-class structure. What could change it: a **new identity
  class** (Tracks A/B below) or a **new mechanism** (Breakthrough 3/4).

## 3. Track A — computational candidate generation (runnable in this repo)

### A.1 Series search for faster 1/π identities (first pass: clean null)

`scripts/series_search_mp.py` searches families
`SB: w_k = ±(6k)!/((3k)!(k!)³ D^{3k})` and
`SA(m): w_k = ±(mk)!/((k!)^m D^{mk})` for identities of shape
Σ (A+Bk)·w_k = q·√d/π with rate beating Chudnovsky's 14.18 digits/term.
Per-slice 3-vector PSLQ ({S_0π, S_1π, √d}), 6 gates, first declared scan
(1,500 candidates) a clean null with full coverage. Cost ≈ 42 ms/candidate.

Open expansions: sign variants; SA(8/10/12) thresholds (D ≥ 474/262/183);
prec-300 / height-10^15 reruns.

### A.2 Expanded BBP-10 basis search (in progress)

`scripts/bbp10_expanded_mp.py` extends the §3.1 basis from 10 to 33 elements,
answering the §8 wishlist literally (*larger heights, residues b ≡ 0, 2 mod 10,
denominators not of the form 10k + b*):

| family | definition | role |
|---|---|---|
| S_b, b=1..9 | Σ 10^{−k}/(10k+b) | weight 1; **adds the missing b = 2** |
| T_b, b=1..9 | Σ 10^{−k}/(10k+b)² | double poles (weight 2) |
| V_b, b=1..9 | Σ 100^{−k}/(100k+b) | base-100 / two-digit class |
| L0..L3 | ln(100/99), ln(10/9), Li₂(1/10), Li₃(1/10) | collapse the b ≡ 0 residue classes |
| π, 1 | — | inhomogeneity |

**Declared claim (tiered by measurability).** For each tier: PSLQ over the
tier's basis elements finds no integer relation of coefficient height
≤ maxcoeff, and the run terminated on the coefficient bound (parsed
"Norm bound: N" with N ≥ maxcoeff — the line prints on *every* failure
path, so the parsed value is the only sound exhaustion criterion). The
tiers and their measured soundness frontier at prec 300 (tol = 1e-305):

| tier | basis | height | outcome |
|---|---|---|---|
| T1 | 11 elements {S_1..S_9, π, 1} | 10^15 | exhausted, N ≈ 1.08e15 — strict superset of §3.1 (adds b = 2) |
| T2 | 20 elements (+T_b double poles) | 10^15 | exhausted, N ≈ 1.03e15 |
| T3 | 29 elements (+V_b base-100) | 10^9 | exhausted, N = 1.109e9 |
| T4 | 33 elements (+L0..L3 polylogs) | 10^9 | exhausted, N = 1.068e9 |

**The wall, characterized.** Above height 10^9 at dim ≥ 29 (and above 10^12
at dim 20→29 boundary cases), PSLQ does not exhaust: it stops on *forced
lattice artifacts* — all-slot vectors of height ~10^13 that "hold" to
prec−1.6 digits. They are flat under recomputation (residual unchanged
from dps 525 to dps 1200: 3.277e-348 / 1.757e-398 — genuine identities
would converge to ~1e-800), and raising precision does not remove them:
the prec-350 and prec-400 ladders each produced the same species at the
corresponding level. The counting is what forces them: dimension × height
digits approaching the working precision. The band (10^9, 10^15] over the
full 33-element basis therefore remains open at prec 300 — documented,
not hidden.

**Soundness protocol** (all measured, none assumed):

- planted-relation gate over the full basis: recovered and verified at
  prec + 150 (operating tol recorded; measured recovery at step ~5k,
  error 7e-327 — far before the noise wall at ~19k steps);
- near-miss gate: target + x_j/7 (outside the integer span) must yield
  nothing that verifies. An *integer* perturbation tests nothing — it
  stays in the span by construction, so PSLQ finds it trivially
  (measured: both tight tolerances "verified" the integer-perturbed
  plant before this was understood);
- every relation reported by any scan re-verified by rebuilding the whole
  basis at prec + 150 and recomputing the full relation vector
  (including the target component — verifying only the basis part misses
  the sign-flipped recovery, measured residual 1.91);
- null results valid only on "Norm bound ≥ maxcoeff" exhaustion
  terminations;
- consistency gate: the 10-element §3.1 configuration must reproduce the
  published run bit-for-bit (2792 steps, Norm bound 1006068502271492) —
  passing.

**Residual gaps (explicitly outside the claim):** pole multiplicity ≥ 3;
poles outside the progressions {10k+b}, {100k+b} (complex/algebraic roots of
general denominators Q(k)); general Lerch values Φ(10^{−1}, m, a). A finite
basis can never cover all rational functions R(k) — this is documented, not
hidden.

### A.3 Certification pipeline (proof is the bottleneck, discovery is cheap)

1. **Numerical.** PSLQ hit at height H (detection reliability guaranteed by
   the gates up to the soundness frontier).
2. **Symbolic.** For hypergeometric summands: WZ certification (Zeilberger's
   creative telescoping; a WZ pair is a machine-checkable proof). Tools to
   evaluate: Maple's holonomic package (Kauers), freud, or a custom
   rational-summand discrete-WZ checker in Python. For π-identities of modular
   nature: the identification route — prove both sides are the same
   modular/holonomic object and verify to sufficient order (Sturm bound),
   the Borwein-style route.
3. **Implementation.** Only after step 2 does a formula become an extraction
   algorithm.

Decision rule: **no implementation work on unproven hits**, however beautiful
the residual.

## 4. Track B — modular-forms / CM-guided generation

### B.1 Why structure, not enumeration

Every known fast-converging π series was found through modular-forms /
complex-multiplication machinery, not enumeration:

- **Chudnovsky:** 640320³ = −j((1+√−163)/2); the series is the canonical CM
  construction at the largest Heegner number (d = 163), with convergence
  14.18 digits/term set by the size of 640320^{3/2}.
- **Ramanujan-type families** (e.g. the 1103/396 series): likewise tied to
  singular moduli at CM points. The exact discriminant attachment per family
  must be verified before being cited — do not copy folklore.
- **BBP-16:** a different mechanism entirely — arctan/polylog at algebraic
  arguments in base 2^4.

Blind enumeration of rational functions at height 10^15 covers a vast but
structureless slab; the known identities live on a measure-zero skeleton that
CM theory explains. Enumeration (Track A) complements structure (Track B); it
does not replace it.

### B.2 Concrete program

1. Enumerate the nine class-number-one discriminants
   d ∈ {1, 2, 3, 7, 11, 19, 43, 67, 163} (Baker–Heegner–Stark).
2. For each: the CM point τ_d, singular modulus j(τ_d), Weber/eta quotients,
   Eisenstein values E_2/E_4/E_6 at τ_d — computed at 200+ digits with
   mpmath, with class-number equations supplying the algebraic relations.
3. Candidate generation: form series Σ_k R(k)·10^{−k} with R(k) built from
   CM data and test the shape Σ R(k)·10^{−k} = a + b·π (a, b rational or
   low-height algebraic) through the existing PSLQ harness.
4. **Document every negative.** A systematic negative table over the nine
   Heegner numbers is itself a publishable extension of §3.1's
   null-result philosophy.

Honest expectation: no known construction maps CM data to a base-10 BBP
formula. Track B searches for whether one exists; the §3.3/§4 meta-theorem is
the prior against.

### B.3 Theoretical sub-tasks (carried from §8)

- **κ lower bound.** Proving κ(π, n) ≥ 2 for infinitely many n (per §8,
  equivalent to infinitely many 0s and 9s in the expansion) — currently out
  of reach; logged as open.
- **p-adic collapse problem** (§4.3, result 3): show no base-10 series can
  merge the two congruences of Proposition 3(iii) into one. This is the
  precise open problem whose resolution would upgrade Proposition 3 from
  structural to quantitative.
- **Information-theoretic lower bounds** for dual-prime vs prime-power bases.

## 5. Decision criteria and honest expectations

- **Null at every reachable height/precision** → extends §3.1's evidence,
  strengthens the conditional-impossibility stance; the paper gains an
  appendix; the computational program pauses.
- **Verified hit** (recomputes at prec+150 *and* survives WZ/modular
  certification) → §5.2 Breakthrough 1: a base-10 extraction algorithm exists.
  Remember the ceiling from §0: extraction would still be linear in `n`; the
  10-second-at-10^20 target additionally needs the O(log n) mechanism that the
  meta-theorem conditionally excludes.
- **The 10-second / 10^(10^12) dream is not on the table under current
  mathematics.** This plan states what is, and keeps the record honest.

## 6. Ordered next steps

1. [done 2026-12-17] Frontier probe: dimension hits verified as flat
   artifacts; maxcoeff/precision/tolerance trade-off mapped (table above).
2. [in progress] `scripts/bbp10_expanded_mp.py`: gates fixed and being
   re-validated; final tiered scan to run; result into
   `results/bbp10_expanded_search.json` with the coverage statement.
3. Draft the results as a new appendix (paper files untouched until the
   owner decides).
4. Evaluate the WZ toolchain (Maple license vs freud vs custom
   rational-summand WZ).
5. Track B.1 sprint: CM table for the nine Heegner numbers; first PSLQ
   battery against the shape Σ R(k)·10^{−k} = a + b·π.