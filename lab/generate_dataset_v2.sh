#!/usr/bin/env bash

set -euo pipefail


LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCENARIO_DIR="${LAB_DIR}/scenarios"
SCRIPT_DIR="${LAB_DIR}/scripts"
RUN_COUNT="${1:?Usage: $0 <run_count>}"

cleanup() {
    #echo "[+] Stopping capture"
    #"${SCRIPT_DIR}/stop_capture.sh" || true
    #sleep 2
    #echo "[+] Removing scenario"
    #"${SCRIPT_DIR}/remove_scenario.sh" || true
    #sleep 2
    echo "[+] Removing lab"
    "${SCRIPT_DIR}/destroy_lab.sh" || true

}

trap cleanup EXIT



echo "[+] Generating dataset"
echo "[+] Scenarios directory: ${SCENARIO_DIR}"
echo "[+] Scripts directory: ${SCRIPT_DIR}"
echo "[+] Runs per scenario: ${RUN_COUNT}"


echo "========================================"
echo "[+] Creating lab"
echo "========================================"
"${SCRIPT_DIR}/create_lab.sh"
sleep 1
echo "========================================"
echo "[+] Verifying lab"
echo "========================================"
"${SCRIPT_DIR}/verify_lab.sh"
sleep 1




for scenario_file in "${SCENARIO_DIR}"/*.sh; do

    scenario="$(basename "${scenario_file}" .sh)"

    echo
    echo "=================================================="
    echo "[+] Scenario: ${scenario}"
    echo "=================================================="

    for ((run=1; run<=RUN_COUNT; run++)); do

        echo
        echo "[+] Run ${run}/${RUN_COUNT}"
        #echo "[+] Executing: ./start_lab.sh ${scenario} ${run}"
        "${SCENARIO_DIR}/${scenario}.sh"
        echo "[+] Executing scenario: ${scenario}"
        "${SCRIPT_DIR}/verify_scenario.sh"
        echo "[+] Starting capture and traffic generation: ${scenario}"
        "${SCRIPT_DIR}/start_capture.sh" "${scenario}" "${run}"
        echo "[+] Running traffic generation script: ${scenario}"
        "${SCRIPT_DIR}/04_traffic_all.sh" "${scenario}"
        echo "[+] Stopping capture: ${scenario}"
        "${SCRIPT_DIR}/stop_capture.sh"
        echo "[+] Removing scenario: ${scenario}"
        "${SCRIPT_DIR}/remove_scenario.sh"


        #"${LAB_DIR}/start_lab.sh" "${scenario}" "${run}"

    done

done

echo
echo "[+] Dataset generation complete"
