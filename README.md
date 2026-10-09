# NCIF and the Conditional Impossibility of Decimal Digit Extraction for π

Supplementary materials for the preprint "NCIF and the Conditional Impossibility of Decimal Digit Extraction for π" by Patrick Böhme.

---

## Overview

This repository accompanies the paper investigating the computational complexity of extracting arbitrary decimal digits from π using the Non-Carry Information Field (NCIF) framework. We establish conditional impossibility results for base-10 O(log n) digit extraction, showing that current O(n log³ n) methods via Chudnovsky are near-optimal under standard assumptions.

**Key Contributions:**
- Formal NCIF theory with oracle equivalence theorem
- Integer-relation (PSLQ) search for base-10 BBP formulas: no relation of coefficient height ≤ 10¹² (10¹⁵ at 300 digits) over 2,374,320 declared candidates, 0 hits (§3.1)
- Carry-isolation analysis establishing κ(n) ∈ Ω(log² n)
- p-adic barrier analysis demonstrating why base-10 is fundamentally harder than base-16

---

## Files

| File | Description |
|------|-------------|
| `NCIF_Theory.md` | Complete paper in Markdown format |
| `NCIF_Theory.tex` | LaTeX source (compressed version) |
| `bibliography.bib` | BibTeX bibliography with key references |
| `scripts/bbp10_search_mp.py` | §3.1 search: validation gates, PSLQ integer-relation test, enumeration of `scripts/jobs/` |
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

**Theorem 2 (Carry-Isolation Window):** κ(n) ∈ Ω(log² n) for extracting the n-th decimal digit of π.

**Theorem 3 (p-adic Barrier):** Dual p-adic barriers (p ∈ {2,5}) establish κ(n) ∈ Ω(log² n) from combined effects.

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

- `phase2_investigation1_lis_pslq.py` tests 9 hard-coded candidates and prints only (measured 1 s); it is not the instrument behind §3.1 (§3.1.1). `scripts/bbp10_search_mp.py` measured 51 s at 150 digits, of which 29 s is the enumeration of 349,350 distinct vectors. Raising `--prec` or `--maxcoeff` increases the PSLQ effort, not the enumeration.
- `pi_research/algorithms/bellard_algorithm.py` computes π via the Bellard series; for moderate precision (hundreds to low thousands of digits) it completes in seconds to minutes. Extracting extremely distant decimal digits (n > 1e5) is currently impractical with this script — use specialized libraries or distributed computation.
- `pi_research/algorithms/bbp_algorithm.py` demonstrates BBP hexadecimal digit extraction (O(log n) in theory for hex digits). Converting BBP hex digits to decimal reliably for very large n requires careful carry handling and is not implemented as a constant-time conversion here.

**Recommended next steps**

- If you want to run large PSLQ sweeps, create a small runner script `scripts/run_pslq.sh` that calls the PSLQ script with increased `mpmath` precision and logs output; run it on a machine with sufficient RAM/CPU or in a batch job.
- Consider using the provided `tests/` to verify changes after edits.

