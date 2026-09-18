#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CAPTURE_NAME="${1:?Usage: $0 <capture-name> <run-number>}"
RUN_NUMBER="${2:?Usage: $0 <capture-name> <run-number>}"
OUTPUT_DIR="${SCRIPT_DIR}/../generated/${CAPTURE_NAME}" #_${RUN_NUMBER}"

mkdir -p "${OUTPUT_DIR}"


PID_FILE="${SCRIPT_DIR}/capture.pid"

if [ -f "${PID_FILE}" ]; then
    echo "Capture already running (PID $(cat "${PID_FILE}"))"
    exit 1
fi

echo "[+] Starting capture"

echo "[+] Starting packet capture on wb-client, and wb-server"
echo "[+] CLIENT_A STARTING"
sudo ip netns exec wb-client tcpdump -i eth0 -nn -s 0 -w "${OUTPUT_DIR}/capture_A_${CAPTURE_NAME}_${RUN_NUMBER}.pcap" >/dev/null 2>&1 &
CAP_A_PID=$!

echo "[+] SERVER_B STARTING"
sudo ip netns exec wb-server tcpdump -i eth0 -nn -s 0  -w "${OUTPUT_DIR}/capture_B_${CAPTURE_NAME}_${RUN_NUMBER}.pcap" >/dev/null 2>&1 &
CAP_B_PID=$!

touch "${PID_FILE}"
ls -la

for i in {1..5}; do
    if ip netns exec wb-client pgrep -x tcpdump >/dev/null &&
       ip netns exec wb-server pgrep -x tcpdump >/dev/null
    then
        echo "[+] ...wait starting captures"
        # echo "${CAP_A_PID}" > "${PID_FILE}"
        # echo "${CAP_B_PID}" >> "${PID_FILE}"
        # echo "[+] Capture PIDs written to ${PID_FILE}"
        # cat "${PID_FILE}"

    fi

    sleep 1
done

echo "[+] Both captures are running"
echo "${CAP_A_PID}" > "${PID_FILE}"
echo "${CAP_B_PID}" >> "${PID_FILE}"
echo "[+] Capture PIDs written to ${PID_FILE}"
cat "${PID_FILE}"

if kill -0 "${CAP_A_PID}" 2>/dev/null && kill -0 "${CAP_B_PID}" 2>/dev/null; then
    echo "[+] Capture started (PID ${CAP_A_PID} and ${CAP_B_PID})"
    exit 0
else
    echo "[-] Failed to start capture"
    rm -f "${PID_FILE}"
    exit 1
fi


# Important options
# -i eth0
# Capture only the namespace interface.
# -nn
# Do not resolve names or service ports.
# That reduces noise and overhead.
# -s 0
# Capture the full packet, not a truncated snap length.
# -w file.pcap
# Write binary PCAP output.
#create the PID file to store the capture process IDs
