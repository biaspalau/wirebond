#!/usr/bin/env bash
set -euo pipefail

echo "Introducing 25ms delay on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem delay 25ms

echo "[+] Verifying the delay configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
