#!/usr/bin/env bash
set -euo pipefail

# Introduce 5% packet loss on the router's server-facing interface
# client
#  -> router
#  -> r-server egress is eth1
#  -> 5% loss
#  -> server

echo "Introducing 5% packet loss on the router's server-facing interface"

sudo ip netns exec wb-router \
    tc qdisc add dev eth1 root netem loss 5%
    
echo "[+] Verifying the loss configuration"
sudo ip netns exec wb-router \
    tc qdisc show dev eth1
