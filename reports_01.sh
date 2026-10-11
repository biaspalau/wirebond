#!/bin/bash

set -e

#mkdir -p evaluation/reports

wirebond compare \
    lab/generated/normal/capture_A_normal_1.pcap \
    lab/generated/normal/capture_B_normal_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/normal_001.json

wirebond compare \
    lab/generated/delay_100ms/capture_A_delay_100ms_1.pcap \
    lab/generated/delay_100ms/capture_B_delay_100ms_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/delay_100ms_001.json

wirebond compare \
    lab/generated/loss_10pct/capture_A_loss_10pct_1.pcap \
    lab/generated/loss_10pct/capture_B_loss_10pct_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/loss_10pct_001.json

wirebond compare \
    lab/generated/duplicate_5pct/capture_A_duplicate_5pct_1.pcap \
    lab/generated/duplicate_5pct/capture_B_duplicate_5pct_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/duplicate_5pct_001.json

wirebond compare \
    lab/generated/reorder_10pct/capture_A_reorder_10pct_1.pcap \
    lab/generated/reorder_10pct/capture_B_reorder_10pct_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/reorder_10pct_001.json

wirebond compare \
    lab/generated/mix_loss_5pct_delay_250ms/capture_A_mix_loss_5pct_delay_250ms_1.pcap \
    lab/generated/mix_loss_5pct_delay_250ms/capture_B_mix_loss_5pct_delay_250ms_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/mix_loss_5pct_delay_250ms_001.json

wirebond compare \
    lab/generated/mix_loss_5pct_jitter_25ms/capture_A_mix_loss_5pct_jitter_25ms_1.pcap \
    lab/generated/mix_loss_5pct_jitter_25ms/capture_B_mix_loss_5pct_jitter_25ms_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/mix_loss_5pct_jitter_25ms_001.json

wirebond compare \
    lab/generated/mix_reorder_10pct_loss_5pct/capture_A_mix_reorder_10pct_loss_5pct_1.pcap \
    lab/generated/mix_reorder_10pct_loss_5pct/capture_B_mix_reorder_10pct_loss_5pct_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/mix_reorder_10pct_loss_5pct_001.json

wirebond compare \
    lab/generated/mix_rate_1mbps_burst_32kbit_delay_50_ms/capture_A_mix_rate_1mbps_burst_32kbit_delay_50_ms_1.pcap \
    lab/generated/mix_rate_1mbps_burst_32kbit_delay_50_ms/capture_B_mix_rate_1mbps_burst_32kbit_delay_50_ms_1.pcap \
    --ip 10.10.2.2 \
    --json-output evaluation/reports/mix_rate_1mbps_delay_50ms_001.json

echo "All comparisons completed successfully."
