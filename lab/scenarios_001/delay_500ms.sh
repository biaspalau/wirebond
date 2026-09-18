#!/usr/bin/env bash
set -euo pipefail

echo "Introducing 500ms delay on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem delay 500ms

echo "[+] Verifying the delay configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
