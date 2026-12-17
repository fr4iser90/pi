# NCIF and the Conditional Impossibility of Decimal Digit Extraction for π

Supplementary materials for the preprint "NCIF and the Conditional Impossibility of Decimal Digit Extraction for π" by Patrick Böhme.

---

## Overview

This repository accompanies the paper investigating the computational complexity of extracting arbitrary decimal digits from π using the Non-Carry Information Field (NCIF) framework. We establish conditional impossibility results for base-10 O(log n) digit extraction; the best known method remains Chudnovsky at O(n log³ n), and its optimality is not proved.

**Key Contributions:**
- Formal NCIF theory with oracle equivalence theorem
- Integer-relation (PSLQ) search for base-10 BBP formulas: no relation of coefficient height ≤ 10¹² (10¹⁵ at 300 digits) over 2,374,320 declared candidates, 0 hits (§3.1)
- Carry-isolation measurement over the first 10⁶ positions of π: mean window κ = 1.222286, maximum 7 — the value equidistribution predicts — so precision is not the obstruction. The general upper bound is κ(x,n) ≤ (μ(x)−1+ε)n + 1 (Proposition 2); the earlier claim κ(n) ∈ Ω(log² n) is retracted (§3.2)
- p-adic structure for p ∈ {2,5}: why base-10 extraction lacks the single-prime shape that makes base-16 work (Proposition 3). Structural only — no lower bound (§3.3)

---

## Files

| File | Description |
|------|-------------|
| `NCIF_Theory.md` | Complete paper in Markdown format |
| `NCIF_Theory.tex` | LaTeX source (compressed version) |
| `bibliography.bib` | BibTeX bibliography with key references |
| `scripts/bbp10_search_mp.py` | §3.1 search: validation gates, PSLQ integer-relation test, enumeration of `scripts/jobs/` |
| `scripts/kappa_measure.py` | §3.2 measurement: Chudnovsky digits in exact integers, κ(n) = r(n) + 1, gates K1–K7 |
| `results/kappa_measurement.json` | §3.2 result: κ distribution over n = 1…10⁶, mean/max, controls, gate outcomes |
| `tests/test_kappa.py` | κ instrument tests (32): planted boundaries, interval definition, sabotage controls, §3.3 valuations, gate exit code |
| `phase2_investigation1_lis_pslq.py` | 9-candidate pattern smoke test; superseded by `scripts/bbp10_search_mp.py` (§3.1.1) |
| `requirements.txt` | Python dependencies for reproducibility |

---

## Reproducibility

### Prerequisites

```bash
python>=3.8
pip install -r requirements.txt
```

**Core dependencies:**
- `numpy` ≥ 1.24.0
- `mpmath` ≥ 1.3.0 (high-precision arithmetic)
- `sympy` ≥ 1.12 (symbolic computation)

### Running Experiments

**BBP-10 search (Section 3.1):**

```bash
python3 scripts/bbp10_search_mp.py --selftest                        # gates only
python3 scripts/bbp10_search_mp.py                                   # the §3.1 result
python3 scripts/bbp10_search_mp.py --prec 300 --maxcoeff 1e15 \
        --out results/bbp10_search_mp_prec300.json                   # confirmation run
```

Five validation gates run first — the proven BBP-16 identity must register as a hit, a
BBP-16 with one denominator perturbed must not, PSLQ must recover a planted relation, and
the linearity and shift identities of the $S_b$ shortcut must hold — and the run aborts if
one fails. The declared space is then tested as an integer relation on
{S₁, S₃, …, S₉, 1, π} and enumerated independently.

**Expected output** (measured in this repo, 2026-10-09):
- 5/5 gates pass → `results/bbp10_gates.json`
- no integer relation with max coefficient ≤ 1e12; PSLQ log
  `Could not find an integer relation. Norm bound: 1206250280639`
- 0 hits among 349,350 distinct coefficient vectors (2,374,320 declared jobs), best 1.227e-05
- `pslq_covers_declared_space: true` — every declared candidate implies a relation of height ≤ 7,200

**Carry-isolation measurement (Section 3.2):**

```bash
python3 scripts/kappa_measure.py --selftest              # gates only
python3 scripts/kappa_measure.py --positions 1000000     # the §3.2 result
```

`--positions` defaults to 100,000, which is **not** the committed result — pass 1000000 explicitly.
The report goes to stdout and is written to `results/kappa_measurement.json` unless `--out` says
otherwise; the exit code is non-zero if a gate failed.

Seven gates run first — K1 the digit string against mpmath, K2 planted 0-run/9-run boundaries
(κ = 2/3/6/12), K3 a negative control that must invent no window, K4 independent re-extraction at
δ = 1…4, K5 the seeded random-digit control, K6 a distant known answer, K7 prefix consistency — and
the script exits non-zero if one is missing. Digits come from Chudnovsky with binary splitting in
exact integers and κ(n) = r(n) + 1 is read off the digit string, so no tolerance or precision sweep
enters the measurement.

**Expected output** (measured in this repo, 2026-10-09):
- 7/7 gates pass → `results/kappa_measurement.json`, 14.46 s total, 10.97 s of it digit generation
- over n = 1…10⁶: mean κ = 1.222286 (equidistribution predicts 1.2222…), maximum 7 at
  n = 761 and n = 193033, counts 799935 / 180043 / 18052 / 1759 / 195 / 14 / 2 for κ = 1…7
- controls: √2 mean 1.22158, e mean 1.21975, seeded random digits 1.22217
- the retracted table `κ = ⌊ln²n⌋` is violated at every measured n ≥ 5 (§3.2.4)

### Parameters (from Section 7.2)

```
Pattern types: 4 (Single, Double, Triple, Quadruple Rational)
Parameter space: a ∈ {1,2,4}, b ∈ {1,3,4,5,6,7,8,9,11,13,14,15,16}  →  2,374,320 jobs
Precision: 150 decimal digits (confirmation run: 300)
Series truncation: first term below 10^-(prec+10)
Hit threshold: candidate and π agree to 40 decimal places (1e-40)
Integer relation: PSLQ, maxcoeff 1e12 (1e15 at 300 digits), maxsteps 200000
```

---

## Key Results

**Theorem 1 (Oracle Equivalence):** True NCIF existence for π is constructively equivalent to random-access oracle existence.

**Proposition 2 (Upper bound on the carry window):** κ(x,n) ≤ (μ(x)−1+ε)n + 1 for n ≥ n₀(ε), where μ(x) is the irrationality measure. For π, μ(π) < ∞ is classical, so a linear worst-case window suffices. Measured over n = 1…10⁶: mean κ = 1.222286, maximum 7 (§3.2). The previous "Theorem 2: κ(n) ∈ Ω(log² n)" is retracted — its only source was `estimated_extra = int(log(n)**2)` in `phase2_investigation1_lis_pslq.py:312`, a placeholder that was never measured (§3.2).

**Proposition 3 (p-adic structure, p ∈ {2,5}):** d_n is fixed by two independent congruences (ℤ/10ℤ ≅ ℤ/2ℤ × ℤ/5ℤ), while base 16 = 2⁴ needs one. Structural, no lower bound. The previous "Theorem 3" is retracted: no p-adic computation existed in the repository, v_2(π − p/q) is not a defined quantity, and v_2(10ⁿ) = v_5(10ⁿ) = n exactly (§3.3, Appendix B).

**Meta-Theorem (Conditional Impossibility):** Base-10 O(log n) extraction for π is impossible under standard assumptions unless either:
- A base-10 BBP formula exists (currently unknown)
- True NCIF exists (oracle-equivalent)

---

## Paper Structure

**Section 2:** NCIF theory, axioms, oracle equivalence, information lower bounds  
**Section 3:** Phase II investigations (integer-relation search, carry-isolation, p-adic barriers)  
**Section 4:** Conditional impossibility meta-theorem with proof sketch  
**Section 5:** Discussion of limitations, breakthroughs, and connections to hex-BBP  
**Section 6:** Practical implications for Chudnovsky algorithm  
**Section 8:** Future work directions  

---

## References

Key papers:
- Bailey-Borwein-Plouffe (1997): O(log n) extraction in base 16
- Chudnovsky (1989): Current O(n log³ n) optimum
- Kolmogorov (1965): Information-theoretic lower bounds

Full bibliography in `bibliography.bib`.

---

## License

This work is licensed under the **Creative Commons Attribution 4.0 International (CC BY 4.0)**.

You are free to:
- **Share** — copy and redistribute the material
- **Adapt** — remix, transform, and build upon the material for any purpose

Under the following terms:
- **Attribution** — You must give appropriate credit to the author

See [LICENSE](LICENSE) for details.

---

## Contact

**Correspondence:** Patrick Böhme

**Paper Subject Classification:**
- 68Q15 (Computational complexity)
- 11Y60 (Number-theoretic computations)
- 11J04 (Irrationality and transcendence)

---

## Citation

If you use this work, please cite:

```bibtex
@unpublished{bohme2024ncif,
  title={NCIF and the Conditional Impossibility of Decimal Digit Extraction for $\pi$},
  author={B{\"o}hme, Patrick},
  year={2025},
  note={Preprint},
  repository={https://github.com/...}
}
```

---

**Status:** Publish-Ready (v3.0)  
**Date:** 2025  
**Keywords:** Computational complexity, Information theory, Oracle complexity, Digital extraction, NCIF, p-adic analysis

---

**Quick Start & Reproducibility (practical)**

- **Install (pip / venv):**

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

- **Run unit tests:**

```bash
# From repo root
PYTHONPATH=. pytest -q
```

- **Run the §3.1 search (gates, PSLQ, enumeration):**

```bash
python3 scripts/bbp10_search_mp.py --selftest   # gates only
python3 scripts/bbp10_search_mp.py              # the §3.1 result, 51 s measured
```

- **Run the §3.2 carry-isolation measurement:**

```bash
python3 scripts/kappa_measure.py --selftest     # gates only
python3 scripts/kappa_measure.py                # the §3.2 result, 14.46 s measured
```

- **Run BBP hex digit examples / Bellard quick test:**

```bash
python pi_research/algorithms/bbp_algorithm.py
python pi_research/algorithms/bellard_algorithm.py
```

- **Nix users (recommended for reproducibility):**

```bash
nix-shell --run "PYTHONPATH=. pytest -q"
# or to run scripts inside the nix shell
nix-shell -p python312Packages.mpmath python312Packages.numpy --run "python3 scripts/bbp10_search_mp.py --selftest"
```

**Expected runtimes / resource notes**

- `scripts/kappa_measure.py` measured 14.46 s for n = 1…10⁶, of which 10.97 s is the Chudnovsky digit generation (1,000,080 digits = positions + margin, guard 20 ⇒ 70,523 terms at 14.1816 digits/term). Cost grows with the digit count, not with a precision sweep: κ is read off the digit string (§3.2.1). `--positions` scales it down for a quick check.
- `phase2_investigation1_lis_pslq.py` tests 9 hard-coded candidates and prints only (measured 1 s); it is not the instrument behind §3.1 (§3.1.1). `scripts/bbp10_search_mp.py` measured 51 s at 150 digits, of which 29 s is the enumeration of 349,350 distinct vectors. Raising `--prec` or `--maxcoeff` increases the PSLQ effort, not the enumeration.
- `pi_research/algorithms/bellard_algorithm.py` computes π via the Bellard series; for moderate precision (hundreds to low thousands of digits) it completes in seconds to minutes. Extracting extremely distant decimal digits (n > 1e5) is currently impractical with this script — use specialized libraries or distributed computation.
- `pi_research/algorithms/bbp_algorithm.py` demonstrates BBP hexadecimal digit extraction (O(log n) in theory for hex digits). Converting BBP hex digits to decimal reliably for very large n requires careful carry handling and is not implemented as a constant-time conversion here.

**Recommended next steps**

- If you want to run large PSLQ sweeps, create a small runner script `scripts/run_pslq.sh` that calls the PSLQ script with increased `mpmath` precision and logs output; run it on a machine with sufficient RAM/CPU or in a batch job.
- Consider using the provided `tests/` to verify changes after edits.

