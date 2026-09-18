#!/usr/bin/env bash

set -euo pipefail
echo "========================================"
echo "Current scenario configuration"
echo "========================================"
sudo ip netns exec wb-router tc qdisc show dev eth1
#sudo ip netns exec wb-router tc qdisc show dev eth0
# sleep 1
echo "========================================"
echo "Removing fault scenario configuration"
echo "========================================"
sudo ip netns exec wb-router tc qdisc del dev eth1 root
#sudo ip netns exec wb-router tc qdisc del dev eth0 root
echo "========================================"
echo "Fault scenario configuration removed"
echo "========================================"


