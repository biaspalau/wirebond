#!/usr/bin/env bash
set -euo pipefail


echo "Introducing 5% packet loss with 10% reordering and 20ms delay on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc replace dev eth1 root netem \
    delay 20ms \
    reorder 10% 50% \
    loss 5%

echo "[+] Verifying the reordering and loss configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
