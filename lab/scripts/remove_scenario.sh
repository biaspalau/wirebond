#!/usr/bin/env bash

set -euxo pipefail

sudo ip netns exec wb-router tc qdisc show dev eth1
sudo ip netns exec wb-router tc qdisc show dev eth0
sleep 1
echo "Removing fault configuration from the router's server-facing interface"
sudo ip netns exec wb-router \
    tc qdisc del dev eth1 root

