#!/usr/bin/env bash
set -euo pipefail

# Introduce 5 Mbps packet rate limit on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 5 Mbps rate limit
#  -> server

echo "Introducing 5 Mbps packet rate limit on the router's server-facing interface"

tc qdisc add dev eth1 root tbf \
    rate 5mbit \
    burst 32kbit \
    latency 50ms

echo "[+] Verifying the rate limit configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
