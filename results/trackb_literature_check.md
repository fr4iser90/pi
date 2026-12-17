# Track B literature check — novelty of the cube-ladder family

Date: 2026-12-17. Continuation of the interrupted "route a und literatur check
bei bedarf!" turn from the previous session.

**Question.** Are the six verified identities of
`scripts/trackb_candidate_generation.py` — "one Ramanujan-type 1/π identity per
class-number-one Heegner number, Chudnovsky summand at c = |j(τ_d)|^{1/3}" — new?
The previous session's first-pass search (Wikipedia, arXiv keyword search) had
found no explicit "one identity per Heegner number" family and recorded this as
a first novelty signal.

## Verdict

**Not new. The novelty signal is retracted.** The cube-ladder family is the
classical **Chudnovsky family**, with complete prior art — including published
proofs and an explicit list of every member:

1. **Chudnovsky–Chudnovsky (1988/1989)** — the family theorem itself.
   HPR Theorem 5.4 below is explicitly attributed to
   D.V. & G.V. Chudnovsky, *Approximation and complex multiplication according
   to Ramanujan*, in Ramanujan Revisited (Andrews et al., eds.), Academic Press,
   1988, pp. 375–472, Eq. (1.4); and *Use of computer algebra for diophantine
   and differential equations*, in Computer Algebra (Jenks, ed.), Dekker, 1989,
   Eq. (4.9).
2. **Hemmecke–Paule–Radu (2025/2026)** — *Computer-assisted construction of
   Ramanujan-Sato series for 1/π*, Ramanujan J. (2026),
   DOI 10.1007/s11139-026-01352-2; earlier RISC Report 25-01,
   DOI 10.35011/risc.25-01. Open access: PMC12946297. Section 5 ("Sato triples
   and Chudnovsky families") contains exactly our family, with the statement
   "all the series for 1/π constructed with the help of MultiSamba are proven
   completely in a rigorous non-numerical manner".
3. **QEta machine-generated list** — every family member explicit, including
   all six of ours (below).

The earlier keyword search could not hit these sources because the literature
indexes this family by **level N** (Sato triples (N, γ_N, τ_N)), never by
"Heegner number": the word does not organize the family pages, and the
discriminants are never named there.

## Evidence 1 — HPR Section 5 (read in full text, PMC12946297)

- **Eq. (92)** — the local expansion with g = E₄(τ), h(τ) = 1/j(τ), Γ = SL₂(ℤ):

  Y(z) = Σₙ c(n)·zⁿ,  c(n) = (1/6)ₙ(1/2)ₙ(5/6)ₙ/((1)ₙ(1)ₙ n!)·1728ⁿ
       = (6n)!/((3n)!(n!)³),

  i.e. **exactly our summand**, and g(τ) = Y(h(τ)) for Im τ large. This is the
  modular identification our Route A was still missing: the ₃F₂(1/6,1/2,5/6;1,1;·)
  is the local expansion of E₄ in 1/j (holonomic existence per Y. Yang,
  Math. Z. 246:1–19, 2004 — HPR ref. [31]).

- **Lemma 5.2 ("Chudnovsky family 1")** — for each N ≥ 2,
  (N, γ_N, τ_N) = (N, [[−1,−1],[1,0]], (−1+i√(4N−1))/(2N)) is a Sato triple for
  SL₂(ℤ), and j(τ_N) = j((1+i√(4N−1))/2) **"evaluates to cubes of integers in
  case that 4N−1 is a Heegner number"**. This is precisely the perfect-cube
  structure of the singular moduli measured in `results/trackb_cm_table.json`,
  seen from the level side.

- **Eq. (95)** — the member N = 17 (4·17−1 = 67; j((1+i√67)/2) = −5280³):

  1760√330/π = Σₙ (10177 + 261702n)·(1/6)ₙ(1/2)ₙ(5/6)ₙ/((1)ₙ(1)ₙ n!)·1728ⁿ/(−5280)³ⁿ

  = 10177·S₀(5280) + 261702·S₁(5280) — **term-for-term our d = 67 identity**
  (committed relation [10177, 261702, −1760·√330-component], verified at
  prec+150 in `results/trackb_candidate_generation.json`).

- **Eq. (87)** — the member N = 41 (Chudnovsky, d = 163):
  426880√10005/π = Σ(545140134n + 13591409)·c(n)/(−640320)³ⁿ — our d = 163 row.

- **Theorem 5.4** — the family theorem, attributed to Chudnovsky (1988) Eq. (1.4)
  and Chudnovsky (1989) Eq. (4.9): series at τ = (1+√−d)/2 with summand
  (6n)!/((3n)!(n!)³) and argument 1/j(τ). "The choice d = 163 gives [87]."
  HPR note that the Chudnovskys restricted validity to τ = (1+√−d)/2, but the
  formula seems to extend to all quadratic irrational τ (their Eq. (98) example:
  τ = i/√7, discriminant −28, reproduces a series Ramanujan already recorded).

## Evidence 2 — QEta "Chudnovsky family" page (all members explicit)

Source: https://hemmecke.github.io/qeta/tutorials/OneOverPiChudnovskyFamily.html
(QEta package, Hemmecke 2025; companion to the HPR paper; supplement page:
https://www.risc.jku.at/people/hemmecke/papers/oneoverpi/).

All 11 family-1 series (N = 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 41) use the
summand (6n)!/((3n)!(n!)³). The page normalizes as 1/π = prefactor·Σ, i.e.
Σ = (1/prefactor)·(1/π). The six Heegner members (4N−1 ∈ {7, 11, 19, 43, 67, 163})
against our committed relations:

| N | 4N−1 = d | c (geometric factor) | QEta poly (A·n+B) | QEta prefactor | Σ = (1/pref)/π | our relation (JSON) | match |
|---|---|---|---|---|---|---|---|
| 2 | 7 | (−1/3375)ⁿ = (−1)ⁿ/15³ | 63n + 8 | √15/75 | 5√15/π | 8·S₀ + 63·S₁ = 5√15/π ([8,63,−5]) | exact |
| 3 | 11 | (−1/32768)ⁿ = (−1)ⁿ/32³ | 154n + 15 | √2/64 | 32√2/π | 15·S₀ + 154·S₁ = 32√2/π ([15,154,−32]) | exact |
| 5 | 19 | (−1/884736)ⁿ = (−1)ⁿ/96³ | 342n + 25 | √6/192 | 32√6/π | 25·S₀ + 342·S₁ = 32√6/π ([−25,−342,32]) | exact |
| 11 | 43 | (−1/884736000)ⁿ = (−1)ⁿ/960³ | 5418n + 263 | √15/3200 | (640/3)√15/π | 789·S₀ + 16254·S₁ = 640√15/π ([789,16254,−640]) | 3× (ours non-primitive: (789,16254) = 3·(263,5418)) |
| 17 | 67 | (−1/147197952000)ⁿ = (−1)ⁿ/5280³ | 261702n + 10177 | √330/580800 | 1760√330/π | 10177·S₀ + 261702·S₁ = 1760√330/π | exact; also HPR Eq. (95) |
| 41 | 163 | (−1/262537412640768000)ⁿ = (−1)ⁿ/640320³ | 545140134n + 13591409 | √10005/4270934400 | 426880√10005/π | 13591409·S₀ + 545140134·S₁ = 426880√10005/π | exact; Chudnovsky, also HPR Eq. (87) |

The remaining family-1 members (N = 7, 13, 19, 23, 29; 4N−1 = 27, 51, 75, 91, 115 —
**not** Heegner) are series with algebraic prefactors/arguments: the rational-integer
subfamily is exactly the six Heegner rungs, matching our battery's hit pattern
(six hits, and the boundary/null structure around d ∈ {1, 2, 3}).

## The d = 2 null is explained — opposite sign branch

Our battery tested the signed summand (−1)^k·(6k)!/((3k)!(k!)³)·c^{−3k} and
exhausted the 10^15 (retested 10^18) coefficient bound at c = 20 with no
relation (`null_rungs: [20]`). The QEta page lists, in **family 2**
(τ_N = i/√N type; N = 2 is Γ-equivalent to i√2, discriminant −8, j = 8000 = 20³):

  Σₙ (28n + 3)·(6n)!/((3n)!(n!)³)·(1/8000)ⁿ = 5√5/π

— a relation at the **same rung c = 20 but with the opposite sign** (argument
+1728/8000 instead of −1728/8000). Sanity check by hand: partial sums ≈ 3.559
vs 5√5/π ≈ 3.5588 ✓. So d = 2 was never "missing from the family" — it lives on
the family-2 (positive-argument) branch, while the family-1 rational subfamily
requires 4N−1 Heegner, which excludes d = 2 (4N−1 = 2 has no integer solution).
Our signed null stands, and is now consistent with the published structure.

## Why the previous search missed it

- The family pages/papers are organized by **level N** (Sato triples), and the
  discriminants −7, −11, −19, −43, −67 are never named as such; "Heegner" appears
  only in passing ("4N−1 is a Heegner number").
- Wikipedia's "Ramanujan–Sato series" article organizes by level/McKay–Thompson
  class and lists only s₁A (−163) and s₁B (−43) at level 1 — the other level-1
  family members are not there.
- The relevant constants (15, 32, 96, 960) appear in the literature only inside
  cube factors like −1/3375, −1/32768, −1/884736000, not as standalone series
  constants, so constant-literal searches fail.

## Related but different (checked, not our family)

- **arXiv 2607.11924** (Fernández Refolio, v7 2026-08-30): analytical evaluation
  of Ramanujan-type series via degree-2/3/7/19 modular transformations at the
  **elliptic** singular moduli k_r, r ∈ {5, 7, 13, 37}. Different parametrization
  (Weber/elliptic k_r, not j-invariant cube roots) — confirmed by the previous
  session's analysis before the interruption. Companion: arXiv 2607.24867
  (k_r, r ∈ {2, 3, 4, 7}, companion harmonic families).
- **arXiv 2606.28966** (Menđušić, 2026): explicit **cubic** Ramanujan–Sato series
  on Γ₀(2)⁺ at D = −163; ~15.01 digits/term (slightly sharper than Chudnovsky),
  coefficients in a cubic field. Related "cubic" direction, but only at −163 and
  with a different summand structure.
- **arXiv 2602.09352** (Campbell–Cooper–Ye, 2026): quadratic-irrational analogues
  of Ramanujan's series for 1/π; classification across all genus-zero
  Γ₀(ℓ)⁺, ℓ ∈ {1,…,36, 38,…,119}; includes the Chudnovsky series and reveals
  interrelations (e.g. the Borwein √61 series — whose constant contains 5280 in a
  real-quadratic, non-CM setting — equivalent by hypergeometric transformation to
  a level-7 rational series). Different axis (real quadratic irrationalities),
  but a useful map of the whole landscape.
- **Survey:** Baruah–Berndt–Chan, "Ramanujan's series for 1/π: a survey", Amer.
  Math. Monthly 116(7):567–587, 2009 (HPR ref. [2]) — general background.

## What remains ours / what is still open

- **Ours:** an independent, gated rediscovery and numerical verification of the
  six identities (PSLQ battery + independent exact-integer code path at 800
  digits), the systematic CM table with the measured perfect-cube structure of
  all nine singular moduli, and the systematic d = 2 signed null — now
  explained by the family-2 branch. Value: reproduction + mapping, not discovery.
- **Certification:** no longer a bottleneck for these six — HPR prove all
  family members rigorously (MultiSamba/holonomic route). The WZ evaluation of
  Plan §6 item 4 is only needed if we pursue identities outside this family.
- **Route A identification step:** answered by the literature — the ₃F₂ is the
  local expansion Y of E₄ in h = 1/j (HPR Eq. (92); Yang's holonomic theorem).
- **Still open (unchanged):** these are π-computation (Ramanujan-type)
  identities, **not** base-10 digit-extraction formulas. The base-10 mapping of
  Plan §B.2 step 3 remains the open Track B target, against the §3.3/§4
  meta-theorem prior.

## Sources (accessed 2026-12-17)

- Hemmecke, Paule, Radu: Ramanujan J. (2026), DOI 10.1007/s11139-026-01352-2;
  RISC Report 25-01, DOI 10.35011/risc.25-01; open access PMC12946297
  (full text read; Section 5, Eqs. (87), (92)–(99), Lemma 5.2, Theorem 5.4,
  reference list).
- QEta Chudnovsky-family list:
  https://hemmecke.github.io/qeta/tutorials/OneOverPiChudnovskyFamily.html;
  supplement index: https://www.risc.jku.at/people/hemmecke/papers/oneoverpi/.
- Wikipedia: "Ramanujan–Sato series" (raw wikitext, level/class organization).
- arXiv API: 2602.09352, 2606.28966, 2607.11924 (abstracts/metadata).
- Chudnovsky, D.V., Chudnovsky, G.V.: Ramanujan Revisited, Academic Press 1988,
  pp. 375–472 (via HPR ref. [10]); Computer Algebra (Jenks, ed.), Dekker 1989,
  pp. 1–81 (via HPR ref. [11]).