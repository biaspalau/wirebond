# Step 50 - Ground-Truth Evaluation Model

## Purpose

The initial WireBond evaluator treated every predicted finding that was not
listed as an expected finding as a false positive.

Controlled experiments showed that this assumption was too restrictive.

A configured impairment may produce secondary packet-level effects that are
real and independently observable even though they were not the primary fault
configured in the lab.

For example, the loss plus jitter scenario produced substantial payload
reordering:

- 740 payload packets with rank changes
- 702 payload ordering inversions

Therefore, labeling the resulting reordering finding as a false positive would
not accurately represent the observed packet evidence.

## Ground-Truth Categories

The evaluation model now distinguishes three finding classes.

### Required findings

These must be detected.

A detected required finding contributes a true positive.

A missing required finding contributes a false negative.

### Allowed secondary findings

These are legitimate secondary observations supported by the behavior of the
configured scenario, but they are not required for successful detection.

An allowed-secondary finding is neutral:

- it does not increase true positives;
- it does not increase false positives;
- it does not increase false negatives.

### Unexpected findings

A predicted finding that is neither required nor explicitly allowed is counted
as a false positive.

## Example

For:

    mix_loss_5pct_jitter_25ms_001

Required findings:

    packet_disappearance
    latency

Allowed secondary finding:

    reordering

WireBond predicted:

    packet_disappearance
    reordering
    latency

Evaluation:

    TP = 2
    FP = 0
    FN = 0

The reordering observation is recorded as an allowed-secondary observation.

## Current Results

Across nine controlled scenarios:

- Top-1 accuracy: 77.78%
- Top-2 accuracy: 100.00%
- Acceptable-set accuracy: 66.67%
- Macro precision: 0.852
- Macro recall: 1.000
- Macro F1: 0.904
- Micro precision: 0.800
- Micro recall: 1.000
- Micro F1: 0.889

There was one allowed-secondary observation.

Three findings remain unexpected:

- latency in reorder_10pct_001
- latency in mix_reorder_10pct_loss_5pct_001
- packet_disappearance in mix_rate_1mbps_delay_50ms_001

## Interpretation

This step changes the evaluation methodology rather than the WireBond
detection algorithm.

The purpose is to avoid penalizing a finding when the packet capture contains
independent evidence that the secondary behavior actually occurred.

Allowed-secondary labels should only be added when supported by controlled
experimental evidence. They should not be used simply to improve evaluation
scores.
