#!/usr/bin/env bash

set -euo pipefail

PID_FILE="capture.pid"

if [ ! -f "${PID_FILE}" ]; then
    echo "No capture is running"
    exit 1
fi
# Read the PID of the running capture from the PID file.
readarray -t PIDS < "${PID_FILE}"

echo "[+] Stopping capture (PIDs ${PIDS[*]})"

for PID in "${PIDS[@]}"; do
    kill -INT "${PID}"
    echo "[+] Waiting for PID ${PID} to terminate gracefully"
# Wait for the process to terminate gracefully
    #wait "${PID}"
    sleep 2
done

for i in {1..5}; do
    ALL_STOPPED=true
    for PID in "${PIDS[@]}"; do
        if kill -0 "${PID}" 2>/dev/null; then
            ALL_STOPPED=false
            break
        fi
    done
    if [ "$ALL_STOPPED" = true ]; then
        break
    fi
    sleep 1
done

rm -f "${PID_FILE}"

echo "[+] Capture stopped"