#!/usr/bin/env bash
set -euo pipefail

# Introduce 100ms latency on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 100 ms delay
#  -> server

echo "Introducing 100ms latency on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem delay 100ms
    
echo "[+] Verifying the latency configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
