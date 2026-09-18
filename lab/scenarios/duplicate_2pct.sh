#!/usr/bin/env bash
set -euo pipefail

echo "Introducing 2% packet duplication on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem duplicate 2%

echo "[+] Verifying the duplication configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
