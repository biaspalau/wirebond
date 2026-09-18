#!/usr/bin/env bash

set -euo pipefail



echo "===================================="
echo "Verifying network namespaces:"
echo "===================================="
echo "  ip netns exec wb-client ping -c 2 10.10.2.2"
echo
ip netns exec wb-client ping -c 2 10.10.2.2
echo
echo "  ip netns exec wb-server ping -c 2 10.10.1.2"
ip netns exec wb-server ping -c 2 10.10.1.2
echo
echo "====================================="
echo "wb-server:8080"
echo "====================================="
sudo ip netns exec wb-server ss -ltnp
echo "===================================="
echo "IPERF3"
echo "====================================="
sudo ip netns exec wb-client iperf3 -c 10.10.2.2 -t 2
echo "====================================="
echo "Lab setup validated!"
echo "====================================="
