#!/usr/bin/env bash
set -euo pipefail

echo "Introducing 2% packet loss with 50ms delay and 25ms jitter on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc replace dev eth1 root netem \
    delay 50ms 25ms \
    loss 2%

echo "[+] Verifying the loss configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
