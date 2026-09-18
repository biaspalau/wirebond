#!/usr/bin/env bash
set -euo pipefail

# Introduce 10% packet reordering on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 10% reordering
#  -> server

echo "Introducing 10% packet reordering on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem delay 20ms reorder 10% 50%

echo "[+] Verifying the reordering configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
