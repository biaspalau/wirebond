#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

SCENARIO="${1:?Usage: $0 <scenario>}"

OUTPUT_DIR="${SCRIPT_DIR}/../generated/${SCENARIO}"
MANIFEST="${OUTPUT_DIR}/manifest.yaml"

TIMESTAMP="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"

if [[ ! -d "${OUTPUT_DIR}" ]]; then
    echo "[!] Output directory does not exist: ${OUTPUT_DIR}"
    exit 1
fi

########################################################################
# Traffic parameters
########################################################################

DST_IP="10.10.2.2"

PING_COUNT="${PING_COUNT:-20}"
PING_INTERVAL="${PING_INTERVAL:-0.5}"

HTTP_REQUESTS="${HTTP_REQUESTS:-10}"
HTTP_URL="http://${DST_IP}:8080/"

IPERF_SECONDS="${IPERF_SECONDS:-20}"
IPERF_MBPS="${IPERF_MBPS:-10}"

########################################################################
# Scenario -> Manifest
########################################################################

PRIMARY_FINDING=""
FAULT_CLASS="single"
FAULTS_YAML=""

if [[ "${SCENARIO}" == "normal" ]]; then

    PRIMARY_FINDING="normal"
    FAULT_CLASS="normal"

    FAULTS_YAML=$(cat <<EOF
faults:
  - type: normal
    configured_value: none
    unit: none
EOF
)

else

    if [[ "${SCENARIO}" == mix_* ]]; then
        FAULT_CLASS="mixed"
        PRIMARY_FINDING="mixed"
        BODY="${SCENARIO#mix_}"
    else
        BODY="${SCENARIO}"
    fi

    IFS='_' read -ra TOKENS <<< "${BODY}"

    FAULTS_YAML="faults:"

    CURRENT_FAULT=""
    CURRENT_YAML=""

    flush_fault() {

        [[ -z "${CURRENT_FAULT}" ]] && return

        FAULTS_YAML+="
  - type: ${CURRENT_FAULT}"

        if [[ -n "${CURRENT_YAML}" ]]; then
            FAULTS_YAML+="${CURRENT_YAML}"
        fi

        CURRENT_FAULT=""
        CURRENT_YAML=""
    }

    for TOKEN in "${TOKENS[@]}"; do

        if [[ "${TOKEN}" =~ ^[0-9] ]]; then

            VALUE="${TOKEN//[!0-9]/}"
            UNIT="${TOKEN//[0-9]/}"

            CURRENT_YAML+="
    parameters:
      - value: ${VALUE}
        unit: ${UNIT}"

        continue
        fi

        flush_fault

        CURRENT_FAULT="${TOKEN}"

        if [[ -z "${PRIMARY_FINDING}" ]]; then
            PRIMARY_FINDING="${TOKEN}"
        fi

    done

    flush_fault

fi

########################################################################
# Manifest
########################################################################

cat > "${MANIFEST}" <<EOF
scenario:
  id: ${SCENARIO}
  timestamp: "${TIMESTAMP}"

classification:
  fault_class: ${FAULT_CLASS}

${FAULTS_YAML}

traffic:
  ping:
    count: ${PING_COUNT}
    interval_seconds: ${PING_INTERVAL}

  http:
    requests: ${HTTP_REQUESTS}

  iperf3:
    duration_seconds: ${IPERF_SECONDS}
    rate_mbps: ${IPERF_MBPS}

capture:
  client_pcap: capture_A_${SCENARIO}.pcap
  server_pcap: capture_B_${SCENARIO}.pcap

expected:
  primary_finding: ${PRIMARY_FINDING}
EOF

echo "[+] Wrote manifest: ${MANIFEST}"
echo
echo "==================== Manifest ===================="
cat "${MANIFEST}"
echo

########################################################################
# Ping
########################################################################

echo "==================== Generating ping traffic ===================="

sudo ip netns exec wb-client \
    ping \
    -c "${PING_COUNT}" \
    -i "${PING_INTERVAL}" \
    "${DST_IP}"

########################################################################
# HTTP
########################################################################

echo "==================== Generating HTTP traffic ===================="

for ((i=1; i<=HTTP_REQUESTS; i++)); do
    sudo ip netns exec wb-client \
        curl -s "${HTTP_URL}" >/dev/null
done

########################################################################
# iperf3
########################################################################

echo "==================== Generating iperf3 traffic ===================="

sudo ip netns exec wb-client \
    iperf3 \
    -c "${DST_IP}" \
    -t "${IPERF_SECONDS}" \
    -b "${IPERF_MBPS}M"
