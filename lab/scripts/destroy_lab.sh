#!/usr/bin/env bash

set -euo pipefail

echo "[+] Removing namespaces"

ip netns del wb-client 2>/dev/null || true
ip netns del wb-router 2>/dev/null || true
ip netns del wb-server 2>/dev/null || true

ip link del c-eth0 2>/dev/null || true
ip link del r-server 2>/dev/null || true
ip link del s-eth0 2>/dev/null || true

echo "[+] Cleanup complete"