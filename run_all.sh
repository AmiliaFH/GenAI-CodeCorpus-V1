#!/usr/bin/env bash
# Runs every reproduction step in order, from the repository root.
# Usage: ./run_all.sh
set -euo pipefail

cd "$(dirname "$0")"

PYV=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')
if [ "$PYV" != "3.11" ]; then
  echo "WARNING: python3 is $PYV. The reported MI values were produced with Python 3.11;"
  echo "         Python >= 3.12 tokenizes f-strings differently and shifts LLOC/MI for some artefacts."
fi

echo "=== Step 00: inventory ==="
(cd scripts/00_inventory && python3 build_inventory.py)

echo -e "\n=== Step 01: GFR (Generation Failure Rate) ==="
(cd scripts/01_gfr && python3 compute_gfr.py)

echo -e "\n=== Step 02: CC (Cyclomatic Complexity) ==="
(cd scripts/02_cc && python3 compute_cc.py)

echo -e "\n=== Step 03: MI (Maintainability Index) ==="
(cd scripts/03_mi && python3 compute_mi.py)

echo -e "\n=== Step 04: SAST (Bandit HIGH-severity findings) ==="
(cd scripts/04_sast && python3 run_bandit_sast.py)

echo -e "\n=== Step 05: ISO/IEC 25010:2023 compliance synthesis ==="
(cd scripts/05_iso_compliance && python3 compute_compliance.py)

echo -e "\n=== Step 06: supplementary analyses ==="
(cd scripts/06_supplementary && python3 compute_supplementary.py)

echo -e "\nAll steps completed. See outputs/ for results."
