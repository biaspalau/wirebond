#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_FILE="${SCRIPT_DIR}/capture.pid"

if [[ ! -f "${PID_FILE}" ]]; then
    echo "[+] No capture.pid file found"
    exit 0
fi

readarray -t PIDS < "${PID_FILE}"

echo "[+] Stopping capture (PIDs: ${PIDS[*]})"

for PID in "${PIDS[@]}"; do

    [[ -z "${PID}" ]] && continue

    if ! kill -0 "${PID}" 2>/dev/null; then
        echo "[+] PID ${PID} does not exist, skipping"
        continue
    fi

    echo "[+] Sending SIGINT to PID ${PID}"
    kill -INT "${PID}"

done

echo "[+] Waiting for captures to stop"

for i in {1..5}; do

    ALL_STOPPED=true

    for PID in "${PIDS[@]}"; do

        [[ -z "${PID}" ]] && continue

        if kill -0 "${PID}" 2>/dev/null; then
            ALL_STOPPED=false
            break
        fi

    done

    if [[ "${ALL_STOPPED}" == true ]]; then
        echo "[+] All capture processes stopped"
        break
    fi

    sleep 1

done

rm -f "${PID_FILE}"

echo "[+] Removed ${PID_FILE}"
echo "[+] Capture stopped"
