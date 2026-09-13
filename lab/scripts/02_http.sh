#!/usr/bin/env bash
set -euo pipefail

# Generate base traffic from wb-client to wb-server
echo "==================== Generating HTTP traffic ===================="
echo "Generating base traffic from wb-client to wb-server..."

for i in {1..10}; do
    sudo ip netns exec wb-client \
        curl -s http://10.10.2.2:8080/ > /dev/null
done
