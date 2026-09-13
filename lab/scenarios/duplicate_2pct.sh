#!/usr/bin/env bash
set -euo pipefail

# Introduce 2% packet duplication on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 2% duplicate
#  -> server

echo "Introducing 2% packet duplication on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem delay 20ms duplicate 2%
    
echo "[+] Verifying the duplication configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1