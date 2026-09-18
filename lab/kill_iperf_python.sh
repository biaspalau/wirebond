#!/usr/bin/env bash
set -euxo pipefail

echo "[+] Kill iperf3 and python3 processes"

sudo pkill -TERM -x iperf3
sudo pkill -TERM -x python3
echo "[+] Verifying that the processes have been terminated"
ps aux | grep -E 'iperf3|http.server|tcpdump' | grep -v grep
