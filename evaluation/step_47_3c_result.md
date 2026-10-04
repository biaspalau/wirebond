# Step 47.3C - Packet Disappearance Scoring Evaluation

## Purpose

The original packet-disappearance rule used binary conditions:

- any boundary observation triggered a fixed penalty;
- directional asymmetry required zero unresolved observations at Capture B.

Controlled scenario results showed that these assumptions were too coarse.

For example, the loss+jitter scenario contained:

- 77 unresolved observations at Capture A;
- 75 of those observations were in the capture interior;
- only 2 occurred near capture boundaries;
- only 1 unresolved observation appeared at Capture B.

Despite this strongly asymmetric interior pattern, the original rule assigned
only weak packet-disappearance evidence.

## Change

The rule was revised to consider:

- number of interior unresolved observations;
- proportion of unresolved observations in the capture interior;
- proportion occurring near capture boundaries;
- strong rather than absolute directional asymmetry.

## Result

Using the same nine previously generated PCAP scenario pairs:

Before:

- Top-1 accuracy: 4/9 (44.44%)
- Top-2 accuracy: 7/9 (77.78%)
- Macro F1: 0.711
- Micro F1: 0.733

After:

- Top-1 accuracy: 6/9 (66.67%)
- Top-2 accuracy: 7/9 (77.78%)
- Macro F1: 0.711
- Micro F1: 0.733

The change improved ranking of packet-disappearance evidence but did not
change overall multi-label precision or recall.

Notably:

- loss+jitter moved packet_disappearance from rank 3 to rank 1;
- reorder+loss moved packet_disappearance from rank 2 to rank 1;
- loss+delay moved latency from rank 2 to rank 3.

This indicates that packet-disappearance ranking improved, while additional
work is required on latency ranking and reordering evidence.
