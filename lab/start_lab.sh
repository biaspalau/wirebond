#!/usr/bin/env bash

set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT_DIR="${LAB_DIR}/scripts"


cleanup() {
    echo "[+] Stopping capture"
    "${SCRIPT_DIR}/stop_capture.sh" || true
    sleep 2
    echo "[+] Removing scenario"
    "${SCRIPT_DIR}/remove_scenario.sh" || true
    sleep 2
    echo "[+] Removing lab"
    "${SCRIPT_DIR}/destroy_lab.sh" || true

}


SCENARIO="${1:-}"
RUN_NUMBER="${2:-1}"
SCENARIO_SCRIPT="${LAB_DIR}/scenarios/${SCENARIO}.sh"

if [[ -z "${SCENARIO}" ]]; then
    echo "Usage: $0 <scenario> <run-number, example:001>"
    echo
    echo "Available scenarios:"
    ls -1 "${LAB_DIR}/scenarios"/*.sh \
        | xargs -n1 basename \
        | sed 's/\.sh$//'
    exit 1
fi

if [[ ! -f "${SCENARIO_SCRIPT}" ]]; then
    echo "Scenario not found: ${SCENARIO}"
    exit 1
fi

trap cleanup EXIT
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
echo "========================================"
echo "[+] Applying scenario ${SCENARIO}"
echo "========================================"
"${SCENARIO_SCRIPT}"
echo "========================================"
echo "[+] Verifying Scenario"
echo "========================================"
"${SCRIPT_DIR}/verify_scenario.sh"
sleep 1
echo "========================================"
echo "[+] Starting capture"
echo "========================================"
"${SCRIPT_DIR}/start_capture.sh" "${SCENARIO}" "${RUN_NUMBER}"
echo "========================================"
echo "[+] Starting traffic: ping | http [8080] | iperf3"
echo "========================================"
"${SCRIPT_DIR}/04_traffic_all.sh" "${SCENARIO}"
echo "========================================"
echo "[+] Scenario completed"
echo "========================================"
