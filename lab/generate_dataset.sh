#!/usr/bin/env bash

set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCENARIO_DIR="${LAB_DIR}/scenarios"

RUN_COUNT="${1:?Usage: $0 <run_count>}"

echo "[+] Generating dataset"
echo "[+] Scenarios directory: ${SCENARIO_DIR}"
echo "[+] Runs per scenario: ${RUN_COUNT}"

for scenario_file in "${SCENARIO_DIR}"/*.sh; do

    scenario="$(basename "${scenario_file}" .sh)"

    echo
    echo "=================================================="
    echo "[+] Scenario: ${scenario}"
    echo "=================================================="

    for ((run=1; run<=RUN_COUNT; run++)); do

        echo
        echo "[+] Run ${run}/${RUN_COUNT}"
        echo "[+] Executing: ./start_lab.sh ${scenario} ${run}"

        "${LAB_DIR}/start_lab.sh" "${scenario}" "${run}"

    done

done

echo
echo "[+] Dataset generation complete"
