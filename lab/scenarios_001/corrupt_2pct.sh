#!/usr/bin/env bash
set -euo pipefail

echo "Introducing 2% packet corruption on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem delay 20ms corrupt 2%

echo "[+] Verifying the corruption configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
