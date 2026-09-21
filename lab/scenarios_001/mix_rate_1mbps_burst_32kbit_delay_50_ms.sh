#!/usr/bin/env bash
set -euo pipefail

# Introduce 1 Mbps packet rate limit on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 1 Mbps rate limit
#  -> server

echo "Introducing 1 Mbps packet rate limit on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc replace dev eth1 root tbf \
    rate 1mbit \
    burst 32kbit \
    latency 50ms



echo "[+] Verifying the rate limit configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
