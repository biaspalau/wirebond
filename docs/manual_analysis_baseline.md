# Manual Analyst Baseline

## Purpose

WireBond must demonstrate that it improves analyst effectiveness relative to
a realistic existing workflow.

The baseline therefore uses ordinary Wireshark/TShark investigation methods,
not an artificial "no tools" workflow.

## General Dual-PCAP Workflow

For each experiment, the analyst receives:

- Capture A;
- Capture B;
- target IP, when applicable;
- no scenario label or impairment description.

The analyst may use:

- Wireshark;
- TShark;
- standard protocol documentation;
- normal online reference lookups.

The analyst may not inspect the scenario manifest until the analysis is
complete.

## Measurements

Record:

1. start time;
2. time to first plausible hypothesis;
3. time to final diagnosis;
4. final diagnosis;
5. whether diagnosis matches configured ground truth;
6. number of major Wireshark filters/actions;
7. number of TCP streams manually inspected;
8. number of external lookups;
9. major uncertainty or alternative explanation;
10. analyst confidence on a 1-5 self-reported scale.

## Delay Workflow

Typical manual process:

1. Open Capture A and Capture B.
2. Apply target-host filter.
3. Identify corresponding TCP flow.
4. Compare source/destination endpoints and TCP stream characteristics.
5. Identify packets that can be correlated by TCP sequence/acknowledgement.
6. Compare timestamps across capture points.
7. Separate forward and reverse directions.
8. Inspect retransmissions and other TCP analysis indicators.
9. Determine whether increased timing occurs consistently in one direction.
10. Record likely location and type of delay.

## Packet-Loss Workflow

1. Open both captures.
2. Filter target host and TCP flow.
3. Inspect retransmission and duplicate-ACK indicators.
4. Compare TCP sequence numbers across captures.
5. Determine whether an upstream observation is absent downstream.
6. Check whether the same byte range appears later as a retransmission.
7. Check for SACK or duplicate-ACK evidence where available.
8. Check capture boundaries.
9. Consider capture loss or offload behavior.
10. Record whether evidence supports packet disappearance between points.

## Duplication Workflow

1. Filter corresponding flows.
2. Compare repeated TCP sequence/acknowledgement observations.
3. Determine whether multiple downstream observations correspond to one
   upstream observation.
4. Distinguish retransmissions from same-packet duplication.
5. Check IP ID and timing where useful.
6. Check whether repeated observations occur near capture boundaries.
7. Record whether evidence supports downstream duplication.

## Reordering Workflow

1. Identify corresponding TCP flow.
2. Correlate packet identities across captures.
3. Compare relative packet order.
4. Separate analysis by flow and direction.
5. Inspect Wireshark out-of-order indicators.
6. Determine whether packet identity is preserved while relative arrival
   ordering changes.
7. Record reordering evidence and uncertainty.

## Analyst Baseline Limitation

The current practicum may initially use a single analyst for timing
measurements.

This limits generalization because results may depend on analyst familiarity,
experience, and prior knowledge.

The final report must identify this as a limitation.

If additional analysts can be recruited, their measurements should be
reported separately rather than pooled without context.
