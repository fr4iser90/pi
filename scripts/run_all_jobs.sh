#!/usr/bin/env bash
# Run all job JSON files in a directory sequentially (or in background if desired)
set -euo pipefail

JOBS_DIR=${1:-scripts/jobs}
OUT_DIR=${2:-logs}
mkdir -p "${OUT_DIR}"

for job in "${JOBS_DIR}"/params_chunk_*.json; do
  if [ ! -f "$job" ]; then
    echo "No job files found in ${JOBS_DIR}"
    exit 1
  fi
  base=$(basename "$job" .json)
  out=${OUT_DIR}/${base}.log
  echo "Running job $job -> $out"
  if [ -n "${IN_NIX_SHELL:-}" ]; then
    PYTHONPATH=. python scripts/pslq_extended.py --param-file "$job" --out "$out"
  else
    nix-shell -p python312Packages.mpmath python312Packages.numpy --run "PYTHONPATH=. python scripts/pslq_extended.py --param-file \"$job\" --out \"$out\""
  fi
done

echo "All jobs processed. Logs in ${OUT_DIR}"
