#!/usr/bin/env bash
set -euo pipefail

# generate ping traffic
echo "Generating ping traffic from wb-client to wb-server..."
echo "==================== Generating ping traffic ===================="
sudo ip netns exec wb-client ping -c 20 -i 0.5 10.10.2.2


# echo "Repeating ping traffic from wb-server to wb-client..."
# sudo ip netns exec wb-server ping -c 10 10.10.1.2
