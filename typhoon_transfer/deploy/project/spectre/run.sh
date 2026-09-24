#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$here/env.sh"
mode="${1:-help}"
if [ "$#" -gt 0 ]; then shift; fi
case "$mode" in
  ota) exec python3 "$here/scripts/run_spectre.py" --case ota --profile reference --threads 2 "$@" ;;
  smoke)
    echo 'Short deterministic transient. This is not an SNDR/precision signoff.'
    exec python3 "$here/scripts/run_spectre.py" --case full --profile ngspice_match --cycles 16 --warmup 4 --output strobe --threads 2 --relref sigglobal --cmin 0 --maxiters 20 --timeout 1800 "$@" ;;
  custom) exec python3 "$here/scripts/run_spectre.py" "$@" ;;
  audit) exec python3 "$here/scripts/audit_runs.py" "$@" ;;
  rebuild) python3 "$here/scripts/regenerate_design.py"; exec python3 "$here/scripts/convert_models.py" --corner all ;;
  *)
    printf '%s\n' 'Usage: bash run.sh ota|smoke|custom|audit|rebuild [arguments]' \
      'ota: OTA1 DC/AC check; append --corner ss|ff|sf|fs.' \
      'smoke: repeat the completed 16-cycle TT transfer test without cmin.' \
      'custom: python runner options; use --help for supported accuracy controls.' \
      'audit: refresh result summary, retaining only true sampling strobes.' \
      'rebuild: regenerate DUT independently, verify source equality, and convert model syntax.'
    ;;
esac
