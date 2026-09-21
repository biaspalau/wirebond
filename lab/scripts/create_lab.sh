#!/usr/bin/env bash

set -euo pipefail

# Clean up first if a previous run exists
for ns in wb-client wb-router wb-server; do
    ip netns del "$ns" 2>/dev/null || true
done

echo "[+] Creating namespaces"

ip netns add wb-client
ip netns add wb-router
ip netns add wb-server

echo "[+] Creating veth pairs"

ip link del c-eth0 2>/dev/null || true
ip link del r-server 2>/dev/null || true
ip link del s-eth0 2>/dev/null || true

ip link add c-eth0 type veth peer name r-client
ip link add r-server type veth peer name s-eth0

echo "[+] Moving interfaces"

ip link set c-eth0  netns wb-client
ip link set r-client netns wb-router

ip link set r-server netns wb-router
ip link set s-eth0 netns wb-server

echo "[+] Renaming interfaces"

ip netns exec wb-client ip link set c-eth0 name eth0
ip netns exec wb-router ip link set r-client name eth0
ip netns exec wb-router ip link set r-server name eth1
ip netns exec wb-server ip link set s-eth0 name eth0

echo "[+] Assigning addresses"

ip netns exec wb-client ip addr add 10.10.1.2/24 dev eth0

ip netns exec wb-router ip addr add 10.10.1.1/24 dev eth0
ip netns exec wb-router ip addr add 10.10.2.1/24 dev eth1

ip netns exec wb-server ip addr add 10.10.2.2/24 dev eth0

echo "[+] Bringing interfaces up"

ip netns exec wb-client ip link set lo up
ip netns exec wb-client ip link set eth0 up

ip netns exec wb-router ip link set lo up
ip netns exec wb-router ip link set eth0 up
ip netns exec wb-router ip link set eth1 up

ip netns exec wb-server ip link set lo up
ip netns exec wb-server ip link set eth0 up

echo "[+] Adding routes"

ip netns exec wb-client ip route add default via 10.10.1.1

ip netns exec wb-server ip route add default via 10.10.2.1

echo "[+] Enabling forwarding"

ip netns exec wb-router sysctl -q -w net.ipv4.ip_forward=1

echo "[+] Disabling common segmentation/coalescing offloads if supported."
sudo ip netns exec wb-client \
    ethtool -K eth0 tso off gso off gro off

sudo ip netns exec wb-server \
    ethtool -K eth0 tso off gso off gro off

echo "===================================="
echo "Topology ready"
echo "===================================="
echo "wb-client : 10.10.1.2"
echo "wb-router : 10.10.1.1 / 10.10.2.1"
echo "wb-server : 10.10.2.2"
echo "====================================="
echo "Starting Application server on wb-server:8080"
echo "===================================="
ip netns exec wb-server python3 -m http.server 8080 --bind 10.10.2.2 > /tmp/wirebond-http.log 2>&1 &
# PID_HTTP_SERVER=$!
# wait $PID_HTTP_SERVER
echo "Application server started!"
echo "===================================="
echo "Starting IPERF3"
echo "===================================="
sudo ip netns exec wb-server iperf3 -s > /tmp/wirebond-iperf3.log 2>&1 &
# PID_IPERF3=$!
# wait $PID_IPERF3
echo "IPERF3 server started on wb-server"
echo "===================================="
echo "Lab setup complete!"
echo "===================================="

# echo "===================================="
# echo "Test:"
# echo "===================================="
# echo "  ip netns exec wb-client ping -c 2 10.10.2.2"
# echo
# ip netns exec wb-client ping -c 2 10.10.2.2
# echo
# echo "  ip netns exec wb-server ping -c 2 10.10.1.2"
# ip netns exec wb-server ping -c 2 10.10.1.2
# echo
# echo "====================================="
# echo "Starting Application server on wb-server:8080"
# echo "===================================="
# ip netns exec wb-server python3 -m http.server 8080 --bind 10.10.2.2 > /tmp/wirebond-http.log 2>&1 &
# sleep 5
# sudo ip netns exec wb-client curl http://10.10.2.2:8080/
# echo
# sudo ip netns exec wb-server ss -ltnp
# echo "Application server test complete!"
# echo "===================================="
# echo "Testing IPERF3"
# echo "===================================="
# sudo ip netns exec wb-server iperf3 -s > /tmp/wirebond-iperf3.log 2>&1 &
# echo "IPERF3 server started on wb-server"
# sleep 5
# echo "Testing IPERF3 from wb-client"
# sudo ip netns exec wb-client iperf3 -c 10.10.2.2 -t 5
# echo "IPERF3 test complete!"
# echo "===================================="
# echo "Test complete!"
# echo "===================================="
