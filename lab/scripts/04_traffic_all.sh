#!/usr/bin/env bash
set -euo pipefail

# generate ping traffic
echo "Generating ping traffic from wb-client to wb-server..."
echo "==================== Generating ping traffic ===================="
sudo ip netns exec wb-client ping -c 20 -i 0.5 10.10.2.2


# Generate base traffic from wb-client to wb-server
echo "==================== Generating HTTP traffic ===================="
echo "Generating base traffic from wb-client to wb-server..."

for i in {1..10}; do
    sudo ip netns exec wb-client \
        curl -s http://10.10.2.2:8080/ > /dev/null
done

# Generate iperf3 traffic from wb-client to wb-server
echo "==================== Generating iperf3 traffic ===================="
echo "Generating iperf3 traffic from wb-client to wb-server..."
sudo ip netns exec wb-client \
    iperf3 -c 10.10.2.2 -t 15