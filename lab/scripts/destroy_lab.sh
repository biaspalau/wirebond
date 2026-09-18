#!/usr/bin/env bash

set -euo pipefail

# echo "[+] Removing namespaces"

# ip netns del wb-client 2>/dev/null || true
# ip netns del wb-router 2>/dev/null || true
# ip netns del wb-server 2>/dev/null || true

# ip link del c-eth0 2>/dev/null || true
# ip link del r-server 2>/dev/null || true
# ip link del s-eth0 2>/dev/null || true

# echo "[+] Cleanup complete"

NAMESPACES=(
    wb-client
    wb-router
    wb-server
)

echo "========================================"
echo " WireBond Lab Cleanup"
echo "========================================"

# Must run as root
if [[ $EUID -ne 0 ]]; then
    echo "[!] This script must be run with sudo."
    echo "    sudo ./destroy_lab.sh"
    exit 1
fi


stop_namespace_processes() {
    local ns="$1"

    # Namespace may not exist
    if ! ip netns list | awk '{print $1}' | grep -qx "$ns"; then
        echo "[-] Namespace $ns does not exist"
        return
    fi

    echo "[+] Checking processes in namespace: $ns"

    mapfile -t pids < <(ip netns pids "$ns" 2>/dev/null || true)

    if [[ ${#pids[@]} -eq 0 ]]; then
        echo "    No running processes"
        return
    fi

    echo "    Found PIDs: ${pids[*]}"
    echo "    Sending SIGTERM..."

    kill -TERM "${pids[@]}" 2>/dev/null || true

    # Give services time to shut down cleanly
    sleep 1

    # Check again for processes that ignored SIGTERM
    mapfile -t remaining < <(ip netns pids "$ns" 2>/dev/null || true)

    if [[ ${#remaining[@]} -gt 0 ]]; then
        echo "    Remaining PIDs: ${remaining[*]}"
        echo "    Sending SIGKILL..."

        kill -KILL "${remaining[@]}" 2>/dev/null || true
        sleep 0.5
    fi
}


echo
echo "[+] Stopping namespace processes"

for ns in "${NAMESPACES[@]}"; do
    stop_namespace_processes "$ns"
done


echo
echo "[+] Removing namespaces"

for ns in "${NAMESPACES[@]}"; do
    if ip netns list | awk '{print $1}' | grep -qx "$ns"; then
        echo "    Removing $ns"
        ip netns del "$ns" 2>/dev/null || true
    else
        echo "    $ns already absent"
    fi
done


echo
echo "[+] Removing leftover WireBond links"

# Normally deleting namespaces removes the veth interfaces too.
# These commands handle partially-created/broken lab states.
ip link del c-eth0 2>/dev/null || true
ip link del r-client 2>/dev/null || true
ip link del r-server 2>/dev/null || true
ip link del s-eth0 2>/dev/null || true


echo
echo "[+] Verifying cleanup"

remaining_ns=$(ip netns list | grep -E 'wb-(client|router|server)' || true)

if [[ -n "$remaining_ns" ]]; then
    echo "[!] WireBond namespaces still exist:"
    echo "$remaining_ns"
else
    echo "    No WireBond namespaces remain"
fi

echo "[+] Checking for leftover WireBond processes"
ps aux | grep -E 'iperf3|http.server|tcpdump' | grep -v grep
echo "[+] Cleanup complete"
