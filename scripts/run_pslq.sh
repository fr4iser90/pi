#!/usr/bin/env bash
# Runner script for PSLQ search (phase2_investigation1_lis_pslq.py)
# Usage: ./scripts/run_pslq.sh [precision] [n_terms] [logfile]

set -euo pipefail

PRECISION=${1:-200}
N_TERMS=${2:-10000}
LOGFILE=${3:-logs/pslq_run_$(date +%Y%m%d_%H%M%S).log}

mkdir -p logs

echo "Running PSLQ search with precision=${PRECISION}, n_terms=${N_TERMS}"
echo "Logging to ${LOGFILE}"

# Prefer nix-shell if available for reproducibility
if [ -n "${IN_NIX_SHELL:-}" ]; then
  # Already inside nix-shell (from shell.nix) — run Python directly
  echo "Detected IN_NIX_SHELL environment; running python directly"
  PYTHONPATH=. python phase2_investigation1_lis_pslq.py > "${LOGFILE}" 2>&1
elif command -v nix-shell >/dev/null 2>&1; then
  # Launch a temporary nix-shell that provides required python packages
  nix-shell -p python312Packages.mpmath python312Packages.numpy --run "PYTHONPATH=. python phase2_investigation1_lis_pslq.py" > "${LOGFILE}" 2>&1
else
  PYTHONPATH=. python phase2_investigation1_lis_pslq.py > "${LOGFILE}" 2>&1
fi

echo "PSLQ run complete. See ${LOGFILE} for output."
