#!/usr/bin/env bash

set -euxo pipefail

sudo ip netns exec wb-router tc qdisc show dev eth1
#sudo ip netns exec wb-router tc qdisc show dev eth0
