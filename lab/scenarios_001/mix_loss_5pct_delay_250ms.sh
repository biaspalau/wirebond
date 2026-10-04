#!/usr/bin/env bash
set -euo pipefail

echo "Introducing 5% packet loss with 250ms delay on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc replace dev eth1 root netem \
    delay 250ms \
    loss 5%

echo "[+] Verifying the loss configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
