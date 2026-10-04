#!/usr/bin/env bash
set -euo pipefail

# Introduce 10% packet loss on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 10% loss
#  -> server

echo "Introducing 10% packet loss on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem loss 10%
    
echo "[+] Verifying the loss configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
