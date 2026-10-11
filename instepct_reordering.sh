#!/bin/bash

set -e

#mkdir -p evaluation/reports

python evaluation/inspect_reordering.py \
    lab/generated/normal/capture_A_normal_1.pcap \
    lab/generated/normal/capture_B_normal_1.pcap \
    --ip 10.10.2.2 \
    > evaluation/normal_001.txt


python evaluation/inspect_reordering.py \
    lab/generated/delay_100ms/capture_A_delay_100ms_1.pcap \
    lab/generated/delay_100ms/capture_B_delay_100ms_1.pcap \
    --ip 10.10.2.2 \
    > evaluation/reordering_delay_100ms.txt



python evaluation/inspect_reordering.py \
    lab/generated/loss_10pct/capture_A_loss_10pct_1.pcap \
    lab/generated/loss_10pct/capture_B_loss_10pct_1.pcap \
    --ip 10.10.2.2 \
    > evaluation/loss_10pct_001.txt



python evaluation/inspect_reordering.py \
    lab/generated/reorder_10pct/capture_A_reorder_10pct_1.pcap \
    lab/generated/reorder_10pct/capture_B_reorder_10pct_1.pcap \
    --ip 10.10.2.2 \
    > evaluation/reorder_10pct_001.txt


python evaluation/inspect_reordering.py \
    lab/generated/mix_loss_5pct_jitter_25ms/capture_A_mix_loss_5pct_jitter_25ms_1.pcap \
    lab/generated/mix_loss_5pct_jitter_25ms/capture_B_mix_loss_5pct_jitter_25ms_1.pcap \
    --ip 10.10.2.2 \
    > evaluation/mix_loss_5pct_jitter_25ms_001.txt



python evaluation/inspect_reordering.py \
    lab/generated/mix_loss_5pct_delay_250ms/capture_A_mix_loss_5pct_delay_250ms_1.pcap \
    lab/generated/mix_loss_5pct_delay_250ms/capture_B_mix_loss_5pct_delay_250ms_1.pcap \
    --ip 10.10.2.2 \
    > evaluation/mix_loss_5pct_delay_250ms_001.txt


python evaluation/inspect_reordering.py \
    lab/generated/mix_reorder_10pct_loss_5pct/capture_A_mix_reorder_10pct_loss_5pct_1.pcap \
    lab/generated/mix_reorder_10pct_loss_5pct/capture_B_mix_reorder_10pct_loss_5pct_1.pcap \
    --ip 10.10.2.2 \
    > evaluation/mix_reorder_10pct_loss_5pct_001.txt

echo "All comparisons completed successfully."
