# Step 48 - Payload-Aware Reordering Evaluation

## Purpose

The previous WireBond findings engine treated ordering changes across all matched
TCP packets as evidence of packet reordering.

Controlled diagnostics showed that packet loss and fixed delay can produce
relative ordering changes primarily among ACK/control packets, even when
payload-bearing packets preserve their relative order.

The goal of this change was to determine whether payload-bearing order changes
provide a more reliable signal for data-path reordering.

## Experimental Observation

The diagnostic analysis separated matched TCP packets into:

- payload-bearing packets
- ACK/control packets

Observed examples included:

### Loss scenario

- payload rank-changed packets: 0
- payload inversions: 0
- ACK/control rank-changed packets: 7
- ACK/control inversions: 4

### Delay scenario

- payload rank-changed packets: 2
- payload inversions: 1
- ACK/control rank-changed packets: 10
- ACK/control inversions: 7

### Reordering scenario

- payload rank-changed packets: 9
- payload inversions: 7
- ACK/control inversions: 0

### Loss + jitter scenario

- payload rank-changed packets: 740
- payload inversions: 702
- ACK/control inversions: 17

These observations suggested that ACK/control ordering changes alone should not
establish a reordering finding.

## Rule Change

WireBond now requires at least:

- 4 payload-bearing packets with rank changes
- 2 payload-bearing ordering inversions

before producing a reordering finding.

ACK/control ordering changes are retained as diagnostic context but do not
independently create a reordering finding.

The thresholds are experimental engineering thresholds derived from the current
controlled dataset. They are not intended to represent universal network
constants and will be evaluated using repeated scenario trials.

## Evaluation Dataset

The same nine historical PCAP pairs were reused so that the algorithm change
could be evaluated without introducing new capture variability.

Scenarios:

- normal
- delay 100 ms
- loss 10%
- duplication 5%
- reordering 10%
- loss 5% + delay 250 ms
- loss 5% + jitter 25 ms
- reordering 10% + loss 5%
- rate 1 Mbps + delay 50 ms

## Results

### Before payload-aware reordering

- Top-1 accuracy: 66.67%
- Top-2 accuracy: 88.89%
- Exact-set accuracy: 22.22%
- Macro precision: 0.667
- Macro recall: 1.000
- Macro F1: 0.785
- Micro precision: 0.632
- Micro recall: 1.000
- Micro F1: 0.774
- False positives: 7
- False negatives: 0

### After payload-aware reordering

- Top-1 accuracy: 77.78%
- Top-2 accuracy: 100.00%
- Exact-set accuracy: 55.56%
- Macro precision: 0.815
- Macro recall: 1.000
- Macro F1: 0.881
- Micro precision: 0.750
- Micro recall: 1.000
- Micro F1: 0.857
- False positives: 4
- False negatives: 0

## Interpretation

The payload-aware rule improved precision while preserving full recall.

Three false reordering findings were removed:

- fixed delay
- packet loss
- loss plus fixed delay

Reordering remained detectable in:

- the configured reordering scenario
- the reordering plus loss scenario
- the jitter scenario containing strong measured payload reordering

This supports the use of payload-bearing ordering changes as stronger evidence
than ACK/control ordering changes when constructing WireBond reordering findings.

## Limitation

The current evaluation uses one historical PCAP pair per scenario. The
thresholds must still be tested against multiple independently generated trials
before they can be considered stable.
