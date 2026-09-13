#!/usr/bin/env bash
set -euo pipefail

SEC="${1:?Usage: $0 <seconds>}"

# Generate iperf3 traffic from wb-client to wb-server
echo "==================== Generating iperf3 traffic ===================="
echo "Generating iperf3 traffic from wb-client to wb-server..."
sudo ip netns exec wb-client \
    iperf3 -c 10.10.2.2 -t "$SEC"