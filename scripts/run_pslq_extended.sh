#!/usr/bin/env bash
# Wrapper to run the extended PSLQ runner with nix-shell if needed
set -euo pipefail

PREC=${1:-300}
N_TERMS=${2:-20000}
OUT=${3:-logs/pslq_extended_$(date +%Y%m%d_%H%M%S).log}

mkdir -p logs

if [ -n "${IN_NIX_SHELL:-}" ]; then
  PYTHONPATH=. python scripts/pslq_extended.py --precision ${PREC} --n_terms ${N_TERMS} --out ${OUT}
elif command -v nix-shell >/dev/null 2>&1; then
  nix-shell -p python312Packages.mpmath python312Packages.numpy --run "PYTHONPATH=. python scripts/pslq_extended.py --precision ${PREC} --n_terms ${N_TERMS} --out ${OUT}"
else
  PYTHONPATH=. python scripts/pslq_extended.py --precision ${PREC} --n_terms ${N_TERMS} --out ${OUT}
fi

echo "Extended PSLQ runner finished. Log: ${OUT}"
