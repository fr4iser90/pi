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
tiers, each at its measured operating point (tol = 10^-(prec+5)):

| tier | basis | prec | height | outcome |
|---|---|---|---|---|
| T1 | 11 elements {S_1..S_9, π, 1} | 300 | 10^15 | exhausted, N ≈ 1.082e15 — strict superset of §3.1 (adds b = 2) |
| T2 | 20 elements (+T_b double poles) | 300 | 10^15 | exhausted, N ≈ 1.030e15 |
| T3 | 29 elements (+V_b base-100) | 300 | 10^9 | exhausted, N ≈ 1.109e9 |
| T4 | 33 elements (+L0..L3 polylogs) | 300 | 10^9 | exhausted, N ≈ 1.057e9 |
| T5 | 33 elements (full basis) | 500 | 10^15 | exhausted, N ≈ 1.008e15 — **full height over the full basis** |

T5 is the headline and logically subsumes T1–T4's exclusion at height
10^15: a relation over a subset basis is a full-basis relation with zero
coefficients on the unused elements. T1–T4 remain as independent
confirmations at prec 300 and as the measured frontier map. Final scan
(2026-12-17, `results/bbp10_expanded_search.json`): all five tiers
exhausted the bound, zero verified hits. T5's margin is thin (+0.8%) but
sound — the published §3.1 run likewise exhausted at +0.6%.

**The wall, characterized — and the ladder through it.** At prec 300, above
height 10^9 at dim ≥ 29 (and above 10^12 at the dim 20→29 boundary cases),
PSLQ does not exhaust: it stops on *forced lattice artifacts* — all-slot
vectors of height ~10^13 that "hold" to prec−1.6 digits. They are flat
under recomputation (residual unchanged from dps 525 to dps 1200 — genuine
identities would converge to ~1e-800), i.e. provably not relations. The
counting is what forces them: dimension × height digits approaching the
working precision. The precision ladder (350/400/450/500 at maxcoeff
10^15) walks through them: at prec 350/400/450 the same artifact species
resurfaces with residual ~10^-(prec−2) (measured 3.277e-348 / 1.757e-398 /
3.247e-447, all flat under recomputation), but **prec 500 exhausts the
bound**: no relation, Norm bound N ≈ 1.008e15 ≥ 10^15 (36564 steps, 751 s;
the probe run terminated at N ≈ 1.053e15 / 36400 steps — both exhaust).
Why prec 500 walks past the wall while 350–450 do not is not characterized
— the T5 claim rests on the measured exhaustion (parsed N ≥ maxcoeff), not
on a mechanism.

**Soundness protocol** (all measured, none assumed):

- planted-relation gate over the full basis: recovered and verified at
  prec + 150 (operating tol recorded; latest prec-300 selftest: recovered
  at tol 1e-305, rel 3.43e-476 recomputed at prec 450 — well before the
  noise wall at ~19k steps);
- negative control (replaces the abandoned target-based near-miss): the
  verifier must REJECT the measured lattice-artifact species — ground
  truth measured (flat residual, dps 525→1200), not conjectured.
  Target-based perturbations are useless as negative controls: rational
  ones stay in the Q-span and are found exactly (measured: target + x_j/7
  yields the exact integer relation (7, −7·coeffs)), integer ones
  trivially stay in the integer span;
- gates run at every tier precision: the full suite at prec 300 (the
  measured artifact regime), rates + planted recovery at prec 500 — a
  tier's null claim needs detection certified at its own operating point;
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

**Status (2026-12-17): steps 1–2 done.** `scripts/trackb_cm_table.py` →
`results/trackb_cm_table.json` computes τ_d and j(τ_d) at 250 digits via
j = E_4³/Δ (Δ = q·∏(1−q^n)^24, E_4 = 1+240·∑σ_3(n)q^n), with five gates,
all passing: class number = 1 (reduced-form count), self-test j(i) = 1728,
integrality of every j(τ_d) (fractional part < 1e-230), convergence under a
+25-term cutoff, and exact match on the seven classically tabulated values.
The two not asserted from memory come out clean: j(τ_{−43}) = −884736000
and j(τ_{−67}) = −147197952000. Full table:

| d | disc | reduced form | j(τ_d) | cube |
|---|---|---|---|---|
| 1 | −4 | (1,0,1) | 1728 | 12³ |
| 2 | −8 | (1,0,2) | 8000 | 20³ |
| 3 | −3 | (1,1,1) | 0 | — |
| 7 | −7 | (1,1,2) | −3375 | (−15)³ |
| 11 | −11 | (1,1,3) | −32768 | (−32)³ |
| 19 | −19 | (1,1,5) | −884736 | (−96)³ |
| 43 | −43 | (1,1,11) | −884736000 | (−960)³ |
| 67 | −67 | (1,1,17) | −147197952000 | (−5280)³ |
| 163 | −163 | (1,1,41) | −262537412640768000 | (−640320)³ |

Measured fact (not folklore): every non-zero singular modulus here is a
perfect cube — 12³ and 20³ positive, the remaining six negative — the same
shape as the Chudnovsky constant 640320³ = −j(τ_{−163}). The CM data is
therefore a ladder of cube-roots 12, 20, 32, 96, 960, 5280, 640320; that is
the structural hook Track B pulls on. Weber/eta quotients and E_2/E_6 at τ_d
(the rest of step 2) are the follow-up; the singular moduli themselves are
the constants any base-10 construction would have to consume.

**Status (2026-12-17): step 3 done — first candidate-generation battery.**
`scripts/trackb_candidate_generation.py` →
`results/trackb_candidate_generation.json`. For each convergent rung c of the
cube ladder (c³ > 1728, i.e. c > 12; the boundary c = 12 and j = 0 at d = 3
are excluded) the Chudnovsky-shape summand w_k = (−1)^k (6k)!/((3k)!(k!)³)
c^{−3k} is summed to its two moments S₀ = Σ w_k, S₁ = Σ k·w_k, and ONE 3-vector
PSLQ per rung (never a stacked vector — the measured dimension trap) tests the
Ramanujan shape A·S₀ + B·S₁ = q·√dd/π, dd = squarefree part of c (the
Chudnovsky choice, a declared restriction). Four gates pass: summand
self-test, the Chudnovsky control (reproduces the known relation exactly —
the known best must register), convergence, and perturbed-relation rejection.
Null only via parsed "Norm bound ≥ maxcoeff"; every hit re-verified at
prec+150.

Result: **6 of the 7 convergent rungs yield verified Ramanujan-type π
identities; only d = 2 (c = 20) is a null** (exhausted the 10^15 bound, no
relation):

| d | c | identity (S₀ = Σw_k, S₁ = Σk·w_k) |
|---|---|---|
| 7 | 15 | 8·S₀ + 63·S₁ = 5√15/π |
| 11 | 32 | 15·S₀ + 154·S₁ = 32√2/π |
| 19 | 96 | 25·S₀ + 342·S₁ = 32√6/π |
| 43 | 960 | 789·S₀ + 16254·S₁ = 640√15/π |
| 67 | 5280 | 10177·S₀ + 261702·S₁ = 1760√330/π |
| 163 | 640320 | 13591409·S₀ + 545140134·S₁ = 426880√10005/π (Chudnovsky) |

Every relation was re-confirmed by an independent code path (exact-integer
summand recurrence, distinct from the battery's) at 800 digits — relative
residuals ~10^{-800}. The Chudnovsky series is therefore not an isolated
miracle: it is the top rung of a cube-ladder family, one Ramanujan-type
identity per Heegner number.

**The d=2 null is robust; the series are ₃F₂.** Retesting c=20 at height 10^18
and with alternative squarefree helpers (dd = 2, 10) still exhausts the
coefficient bound with no relation — the null is not a coverage gap.
Structurally the moment series is a generalized hypergeometric: the summand
ratio is a_{k+1}/a_k = 1728·(k+1/6)(k+1/2)(k+5/6)/(k+1)³ (1728 = 6⁶/27), so
S₀(c) = ₃F₂(1/6, 1/2, 5/6; 1, 1; −1728/c³) and S₁ = −(c/3)·dS₀/dc. Each
identity is therefore a CM-point evaluation of one ₃F₂ and its derivative —
the natural home for the §A.3 certification (WZ / modular identification). The
square is explicit (Clausen-type, numerically verified at c = 15, 96, 640320):
S₀(c) = [₂F₁(1/12, 5/12; 1; −1728/c³)]², the inner ₂F₁ sitting exactly on the
Clausen condition c = a+b+1/2 — so each identity couples a squared
hypergeometric CM value to q√dd/π.

**Route A started (2026-12-17): Eisenstein data at the CM points.**
`scripts/trackb_eisenstein_cm.py` → `results/trackb_eisenstein_cm.json`
computes E₂, E₄, E₆ at all nine Heegner points — the plan's "rest of step 2"
and the raw material for the modular identification. Four gates pass:
E₂(i) = 3/π exactly (residuum 0.0 — τ = i is the fixed point of τ → −1/τ, so
the quasi-modular anomaly E₂(−1/τ) = τ²E₂(τ) − 6iτ/π pins the 1/π mechanism
that is the inhomogeneity of every identity); E₄³ − E₆² = 1728·Δ at every
point (cross-certifies the three q-expansions against each other); j = E₄³/Δ
reproduces the tabulated singular moduli; convergence under a +25-term cutoff.
Two structural notes: the hypergeometric argument is z = −1728/c³ = −(12/c)³
(a negative perfect cube, since 1728 = 12³) — a cubic/Weber-structure hint;
and at the top rung E₂ = E₄ = E₆ = 1 to working precision (|q| ~ e^{−40}), so
the CM-point Eisenstein values alone do NOT reveal the ₃F₂. The identification
(which modular object each ₃F₂ equals) was the open step — **the literature
check answered it**: the ₃F₂(1/6,1/2,5/6;1,1;·) is the local expansion Y of
E₄ in h = 1/j (Hemmecke–Paule–Radu Eq. (92), holonomic existence per Y. Yang,
Math. Z. 246:1–19, 2004); the CM-point evaluations come from the Sato
construction at τ_N. See `results/trackb_literature_check.md`.

**Literature check done (2026-12-17, `results/trackb_literature_check.md`):
the six identities are NOT new — the cube-ladder family is the classical
Chudnovsky family.** Prior art: Chudnovsky–Chudnovsky family theorem (Ramanujan
Revisited, Academic Press 1988, Eq. (1.4); Computer Algebra, Dekker 1989,
Eq. (4.9)), made algorithmic and fully proven by Hemmecke–Paule–Radu (Ramanujan
J. 2026, DOI 10.1007/s11139-026-01352-2, open access PMC12946297). Their
Section 5 contains exactly our summand (Eq. (92): Y(z) = Σ(6n)!/((3n)!(n!)³)zⁿ,
the local expansion of E₄ in 1/j), the family lemma (Lemma 5.2: Sato triples
for every N ≥ 2 with j(τ_N) an integer cube iff 4N−1 is a Heegner number), and
explicit members matching ours term-for-term (Eq. (95) = our d=67 identity;
Eq. (87) = Chudnovsky). The QEta family list
(https://hemmecke.github.io/qeta/tutorials/OneOverPiChudnovskyFamily.html)
makes all six explicit (N = 2, 3, 5, 11, 17, 41 ↔ d = 7, 11, 19, 43, 67, 163;
our d=43 relation is 3× the primitive one). The **d=2 null is explained**:
family 2 (τ_N = i/√N type) carries the same rung with the OPPOSITE sign —
Σ(28n+3)·summand·(1/8000)ⁿ = 5√5/π at 8000 = 20³ — while the family-1
rational subfamily requires 4N−1 Heegner, which d=2 fails. The earlier
"first novelty signal" (no one-identity-per-Heegner family found) is retracted:
the literature indexes the family by level N (Sato triples), never by Heegner
number, so keyword searches missed it. Certification is no longer a bottleneck
for these six (HPR prove all family members rigorously). What remains ours:
the independent gated rediscovery, the CM-table perfect-cube measurement, the
systematic signed null — reproduction and mapping, not discovery. And what the
identities are NOT: these are π-computation (Ramanujan-type) identities at CM
points, not base-10 digit-extraction formulas — the base-10 mapping of step 3's
original target remains open.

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
2. [done 2026-12-17] `scripts/bbp10_expanded_mp.py`: final scan complete —
   gates pass at prec 300 (full suite, incl. exact §3.1 reproduction and
   artifact rejection) and prec 500 (rates + planted recovery, residual
   0.0 recomputed at prec 650); all five tiers exhausted the coefficient
   bound, zero verified hits. Record: `results/bbp10_expanded_search.json`.
3. [drafted 2026-12-18] Results drafted as `APPENDIX_D_draft.md` (Track A
   expanded-search null + series-search null; Track B CM table, six identities +
   d=2 null, ₃F₂/Clausen structure, literature check — family known, novelty
   retracted; Route A Eisenstein infrastructure). Paper files
   (`NCIF_Theory.md`/`.tex`) untouched pending owner decision.
4. Evaluate the WZ toolchain (Maple license vs freud vs custom
   rational-summand WZ).
5. [CM table + first battery done 2026-12-17] Track B sprint. Part 1: CM
   table — `scripts/trackb_cm_table.py`, five gates,
   `results/trackb_cm_table.json`. Part 2: candidate generation —
   `scripts/trackb_candidate_generation.py`,
   `results/trackb_candidate_generation.json`: the Chudnovsky-shape summand
   at each convergent cube-ladder rung gives 6 verified Ramanujan-type π
   identities (d = 7, 11, 19, 43, 67, 163) and one null (d = 2); Chudnovsky
   is the top rung, not an isolated miracle. **Update 2026-12-17: literature
   check done — the family is known (Chudnovsky 1988/89; Hemmecke–Paule–Radu
   2025/26 with full proofs; the QEta list makes all six members explicit), the
   d=2 null is explained by the family-2 sign branch, and the modular
   identification of the ₃F₂ is answered (HPR Eq. (92)).** Record:
   `results/trackb_literature_check.md`. Remaining Track B targets: the
   still-open base-10 mapping (against the §3.3/§4 meta-theorem prior), and —
   only if pursuing identities outside the Chudnovsky family — the WZ toolchain
   evaluation of item 4.