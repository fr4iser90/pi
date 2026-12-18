# Appendix D: Computational Search Results (December 2026)

> **Status: draft.** Paper files (`NCIF_Theory.md`, `NCIF_Theory.tex`) are untouched
> until the owner decides (Research Plan §6.3). Every number below is transcribed
> from the cited `results/*.json` evidence file; gates are exactly as recorded there.
> Nothing in this appendix is a proof; each claim is a *measurement* with its bound.

---

## D.0 Scope and honest status

Two tracks were run in the December 2026 sprint. One honest conclusion each:

- **Track A (base-10 BBP search): null at every reachable height and precision.**
  No base-10 BBP-type identity for π was found. This *extends* §3.1 and
  *strengthens* the conditional-impossibility stance of §4 — it does not prove
  non-existence, which would require an unconditional argument (§3.1.5 applies
  unchanged).

- **Track B (CM cube ladder): six Ramanujan-type identities rediscovered and
  verified at relative residuals down to ~10⁻⁴⁷⁶ — but a literature check shows
  they are the *known* Chudnovsky family.** This is reproduction and mapping,
  **not discovery**. The earlier "first novelty signal" (no
  one-identity-per-Heegner-number family found) is **retracted** (§D.2.4).

The single genuinely open item is the **base-10 mapping** of the CM data, which
the §3.3/§4 meta-theorem is the prior against (§D.3).

---

## D.1 Track A — expanded BBP-10 integer-relation search

### D.1.1 Basis (33 elements)

`S_b = Σ_{k≥1} 10^{−k}/(10k+b)`, `T_b = Σ_{k≥1} 10^{−k}/(10k+b)²` (b = 1..9);
`V_b = Σ_{k≥1} 100^{−k}/(100k+b)` (b = 1..9); polylogarithms
`L0 = ln(100/99)`, `L1 = ln(10/9)`, `L2 = Li₂(1/10)`, `L3 = Li₃(1/10)`;
plus `π` and `1`. Evidence: `results/bbp10_expanded_search.json`.

### D.1.2 Tiers and results

| tier | dim | prec | maxcoeff | norm bound | exhausted | hits |
|---|---|---|---|---|---|---|
| T1 (superset of §3.1) | 11 | 300 | 10¹⁵ | 1.082·10¹⁵ | yes | 0 |
| T2 (+ double poles) | 20 | 300 | 10¹⁵ | 1.030·10¹⁵ | yes | 0 |
| T3 (+ base-100 poles) | 29 | 300 | 10⁹ | 1.109·10⁹ | yes | 0 |
| T4 (full 33, + polylogs) | 33 | 300 | 10⁹ | 1.057·10⁹ | yes | 0 |
| **T5 (full 33, prec 500, full height)** | **33** | **500** | **10¹⁵** | **1.008·10¹⁵** | **yes** | **0** |

All five tiers report `exhausted_coefficient_bound = true`,
`verified_hit = false`, and the global `hits` list is empty. T5 is the headline:
33-element basis at 500 digits, coefficient height 10¹⁵, 36 564 PSLQ steps,
termination "Could not find an integer relation."

### D.1.3 Validation gates (both precisions passed)

**prec 300:** series families reach target precision (max deviation 3.08·10⁻³¹¹);
§3.1 run reproduced *exactly* (2792 steps, norm bound 1006068502271492); a planted
full-basis relation is recovered **and** verified (residual 4.53·10⁻⁴⁷⁴,
recomputed at 450 digits); the verifier *rejects* the measured lattice-artifact
species (negative control: rel 1.74·10⁻²⁵⁴, `verified = False`).

**prec 500:** series families reach target precision (max deviation 1.87·10⁻⁵¹¹);
a planted full-basis relation is recovered **and** verified (residual 0.0,
recomputed at 650 digits).

### D.1.4 Statement and limits

No integer relation exists on the 33-element basis at coefficient height 10¹⁵
(500 digits). This is a **height-bounded necessary-condition test**, not a proof
that no base-10 BBP formula exists. Declared residual gaps (not covered): pole
multiplicity ≥ 3; poles outside {10k+b} and {100k+b}; general Lerch values
Φ(10⁻¹, m, a).

### D.1.5 Series search for a faster 1/π identity — null

Search for identities `Σ (A + Bk)·w_k(D) = q·√d/π` with rate **> 14.18164746272548**
digits/term (the Chudnovsky rate at D = 640320). Two families: SB (Chudnovsky
shape, sign −1) and SA(m) (Ramanujan shape, sign +1). 1500 candidates scanned
(SB: D = 640321..640820; SA4: D = 14046..14545; SA6: D = 1387..1886), 6/6 gates
passed:

- G1 Chudnovsky identity recovered: rel = [13591409, 545140134, −426880];
- G2 Ramanujan identity recovered: rel = [4412, 105560, −9801];
- G3 perturbed D = 640321 does **not** register (15 slices, all exhausted);
- G4 PSLQ recovers a planted relation (coeffs [−3, 7, −5], residual 0.0);
- G5 truncation tail below 10⁻¹⁷⁰ (max deviation 3.02·10⁻¹⁷¹);
- G6 rate formula matches the exact term ratio (max deviation 5.4·10⁻⁴).

Result: **0 hits**, `null_result_covers_declared_space = true`. No 1/π series
faster than Chudnovsky exists in the declared space. Evidence:
`results/series_search_mp.json`, gates in `results/series_search_gates.json`.

---

## D.2 Track B — the CM cube ladder

### D.2.1 CM table: the nine singular moduli are perfect cubes

`j = E₄³/Δ` evaluated at the nine class-number-one CM points (mp.dps = 250).
All five gates passed (class number 1; self-test j(i) = 1728; integrality;
known values match; convergence). Evidence: `results/trackb_cm_table.json`.

| d | disc | j | cube structure | c = \|j\|^{1/3} |
|---|---|---|---|---|
| 1 | −4 | 1728 | 12³ | 12 |
| 2 | −8 | 8000 | 20³ | 20 |
| 3 | −3 | 0 | degenerate | — |
| 7 | −7 | −3375 | (−15)³ | 15 |
| 11 | −11 | −32768 | (−32)³ | 32 |
| 19 | −19 | −884736 | (−96)³ | 96 |
| 43 | −43 | −884736000 | (−960)³ | 960 |
| 67 | −67 | −147197952000 | (−5280)³ | 5280 |
| 163 | −163 | −262537412640768000 | (−640320)³ | 640320 |

Every non-zero singular modulus is a **perfect cube** — the "cube ladder". The
convergent rungs are those with c³ > 1728 (i.e. c > 12); d = 1 (c = 12) is the
divergence boundary (rate 0) and d = 3 (j = 0) is degenerate.

### D.2.2 Candidate generation: six verified identities and one null

Method: 3-vector PSLQ on `[S₀·π, S₁·π, √dd]`, where dd is the squarefree part of
c and the summand is `(−1)^k·(6k)!/((3k)!(k!)³)·c^{−3k}`; prec 300, maxcoeff 10¹⁵,
verification margin 150 digits. Evidence: `results/trackb_candidate_generation.json`.

| d | c | dd | relation [A, B, q] | identity | verify residual |
|---|---|---|---|---|---|
| 7 | 15 | 15 | [8, 63, −5] | 8·S₀ + 63·S₁ = 5√15/π | 5.91·10⁻⁴⁵⁶ |
| 11 | 32 | 2 | [15, 154, −32] | 15·S₀ + 154·S₁ = 32√2/π | 7.05·10⁻⁴⁵⁸ |
| 19 | 96 | 6 | [−25, −342, 32] | 25·S₀ + 342·S₁ = 32√6/π | 1.96·10⁻⁴⁶⁰ |
| 43 | 960 | 15 | [789, 16254, −640] | 789·S₀ + 16254·S₁ = 640√15/π | 1.8·10⁻⁴⁶⁰ |
| 67 | 5280 | 330 | [−10177, −261702, 1760] | 10177·S₀ + 261702·S₁ = 1760√330/π | 1.23·10⁻⁴⁶⁴ |
| 163 | 640320 | 10005 | [13591409, 545140134, −426880] | Chudnovsky | 1.58·10⁻⁴⁶⁸ |
| **2** | **20** | 5 | **— none —** | **null (bound exhausted, 1.14·10¹⁵)** | — |

All six hits were recomputed at prec+150 (450 digits) and verified; absolute
residuals 5.9·10⁻⁴⁵⁶..1.6·10⁻⁴⁶⁸, relative 2.4·10⁻⁴⁵⁷..3.7·10⁻⁴⁷⁶. Gates passed:
G1 summand recurrence matches
(6k)!/((3k)!(k!)³) for k = 0..10; G2 Chudnovsky control registers *and* verifies;
G3 series converge (cutoff +50 digits, max deviation 7.6·10⁻³⁰⁷); G4 verifier
rejects a perturbed relation. `null_rungs = [20]`.

### D.2.3 Structural identification (₃F₂ / Clausen)

The summand ratio is `1728·(k+1/6)(k+1/2)(k+5/6)/(k+1)³` (with 1728 = 6⁶/27),
hence

  S₀(c) = ₃F₂(1/6, 1/2, 5/6; 1, 1; −1728/c³),  S₁ = −(c/3)·dS₀/dc,

and a Clausen-type identity (numerically verified):

  S₀(c) = [₂F₁(1/12, 5/12; 1; −1728/c³)]².

The hypergeometric argument z = −1728/c³ = −(12/c)³ is a **negative perfect cube**
(since 1728 = 12³) — a cubic/Weber-structure hint. Each identity couples a
*squared* hypergeometric CM value to q·√dd/π.

### D.2.4 Literature check — the family is known (novelty retracted)

The six identities are members of the **classical Chudnovsky family**:

1. **Family theorem (prior art).** Chudnovsky–Chudnovsky, *Approximation and
   complex multiplication according to Ramanujan*, in Ramanujan Revisited
   (Academic Press, 1988), Eq. (1.4); and *Use of computer algebra for diophantine
   and differential equations*, in Computer Algebra (Dekker, 1989), Eq. (4.9).
2. **Algorithmic construction with complete proofs.** Hemmecke–Paule–Radu,
   *Computer-assisted construction of Ramanujan-Sato series for 1/π*, Ramanujan
   J. (2026), DOI 10.1007/s11139-026-01352-2 (open access PMC12946297), §5.
   Their Eq. (92) is exactly our summand, as the local expansion of E₄ in 1/j;
   Lemma 5.2 gives Sato triples for every N ≥ 2 with `j(τ_N)` an integer cube
   **iff 4N−1 is a Heegner number**; their Eq. (95) is our d = 67 identity
   term-for-term, and Eq. (87) is Chudnovsky (d = 163).
3. **Explicit member list.** The QEta family page
   (https://hemmecke.github.io/qeta/tutorials/OneOverPiChudnovskyFamily.html)
   makes all six explicit: N = 2, 3, 5, 11, 17, 41 ↔ d = 7, 11, 19, 43, 67, 163.
   Our d = 43 relation is 3× the primitive one (263, 5418).
4. **The d = 2 null is explained.** QEta *family 2* (τ_N = i/√N type) carries the
   same rung with the **opposite sign**:
   `Σ (28n+3)·(6n)!/((3n)!(n!)³)·(1/8000)ⁿ = 5√5/π` at 8000 = 20³. The
   family-1 rational subfamily requires 4N−1 to be Heegner, which d = 2 fails —
   so the signed null at c = 20 is consistent with the published structure.

**Conclusion.** The cube-ladder family is *not new*. The earlier novelty signal is
retracted: the literature indexes this family by **level N** (Sato triples) and
never by "Heegner number", which is why keyword searches missed it. The value of
Track B is an **independent, gated rediscovery and verification** plus the CM-table
perfect-cube measurement and the systematic signed null — reproduction and
mapping, not discovery. Full record: `results/trackb_literature_check.md`.

### D.2.5 Route A — Eisenstein series at the CM points (infrastructure, no identity)

E₂, E₄, E₆ computed at the nine CM points (mp.dps = 250); standard identities
verified (E₄³ − E₆² = 1728·Δ, j = E₄³/Δ, E₂ fixed point at i). At the top rung
(d = 163) E₂ = E₄ = E₆ = 1 to working precision (|q| ~ 3.8·10⁻¹⁸), so the
CM-point Eisenstein values alone do **not** reveal the ₃F₂. **No π-identity is
claimed or certified here.** The modular identification of the ₃F₂ was answered by
the literature (Hemmecke–Paule–Radu Eq. (92)), not by this route. Evidence:
`results/trackb_eisenstein_cm.json`.

---

## D.3 What remains open

- **Base-10 mapping of the CM data** — the one live Track B target, and it runs
  against the §3.3/§4 meta-theorem prior. Honest expectation (Plan §B.2): no known
  construction maps CM data to a base-10 BBP formula.
- **p-adic collapse problem** (§4.3, result 3): show no base-10 series can merge
  the two congruences of Proposition 3(iii) into one — the precise step that would
  upgrade Proposition 3 from structural to quantitative.
- **κ lower bound** (§3.2): proving κ(π, n) ≥ 2 for infinitely many n — currently
  out of reach (equivalent to infinitely many 0s and 9s in the decimal expansion).

---

## D.4 Evidence index

| claim | evidence file | gates |
|---|---|---|
| 5/5 tiers exhausted, 0 hits (T5 prec 500) | `results/bbp10_expanded_search.json` | prec 300 + prec 500 suites |
| §3.1 reproduced (2792 steps) | `results/bbp10_search_mp_prec300.json` | 5 gates (incl. BBP-16 HIT, perturbed no-HIT) |
| faster-1/π search null, space covered | `results/series_search_mp.json` | G1–G6 |
| 9 singular moduli, perfect cubes | `results/trackb_cm_table.json` | A–E |
| 6 identities + d=2 null, verified | `results/trackb_candidate_generation.json` | G1–G4 |
| Eisenstein at CM points, no identity | `results/trackb_eisenstein_cm.json` | G1–G4 |
| family is known, novelty retracted | `results/trackb_literature_check.md` | — (literature) |