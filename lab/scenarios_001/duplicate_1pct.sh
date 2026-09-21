#!/usr/bin/env bash
set -euo pipefail

# Introduce 1% packet duplication on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 1% duplicate
#  -> server

echo "Introducing 1% packet duplication on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem duplicate 1%

echo "[+] Verifying the duplication configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
