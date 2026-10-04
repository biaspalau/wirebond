#!/usr/bin/env bash
set -euo pipefail

# Introduce 50ms delay with 25ms jitter on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 50 ms delay with 25 ms jitter
#  -> server

echo "Introducing 50ms delay with 25ms jitter on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem delay 50ms 25ms

echo "[+] Verifying the latency configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
