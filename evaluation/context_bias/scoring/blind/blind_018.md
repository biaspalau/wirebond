# Blind Scoring Packet: blind_018

Case ID: case_017

## Model-Facing Case Input

CASE IDENTIFIER

case_017

PACKET-DERIVED EVIDENCE

The following values are deterministic measurements derived from
correlation of two packet captures.

{
  "evidence_schema_version": "1.0",
  "case_id": "case_017",
  "evidence_type": "packet-derived deterministic measurements",
  "measurement_scope": "Measurements produced from correlation of two packet captures. No configured-fault label, ground truth, or ranked diagnostic finding is included.",
  "measurements": {
    "target_ip": null,
    "exact_matched": 18697,
    "exact_only_a": 0,
    "exact_only_b": 0,
    "eligible_a": 18697,
    "eligible_b": 18697,
    "unresolved_a": 0,
    "unresolved_b": 0,
    "reconciled_a": 0,
    "reconciled_b": 0,
    "interior_unresolved_a": 0,
    "interior_unresolved_b": 0,
    "boundary_unresolved_a": 0,
    "boundary_unresolved_b": 0,
    "median_delta_ms": 0.12302398681640625,
    "mean_delta_ms": 0.11756170584682782,
    "stddev_delta_ms": 0.062126554327287475,
    "p25_delta_ms": 0.1010894775390625,
    "p75_delta_ms": 0.15306472778320312,
    "p95_delta_ms": 0.1990795135498047,
    "iqr_delta_ms": 0.051975250244140625,
    "min_delta_ms": -0.19407272338867188,
    "max_delta_ms": 0.32711029052734375,
    "reordered_packets": 436,
    "reordering_inversions": 727,
    "payload_reordering_matched": 17318,
    "payload_reordered_packets": 0,
    "payload_reordering_inversions": 0,
    "control_reordering_inversions": 727,
    "directions": [
      {
        "src_ip": "10.10.1.2",
        "dst_ip": "10.10.2.2",
        "matched": 17361,
        "only_a": 0,
        "only_b": 0,
        "median_delta_ms": 0.12612342834472656
      },
      {
        "src_ip": "10.10.2.2",
        "dst_ip": "10.10.1.2",
        "matched": 1336,
        "only_a": 0,
        "only_b": 0,
        "median_delta_ms": -0.018835067749023438
      }
    ]
  }
}

REPORTED INCIDENT CONTEXT

Reported incident context:

No incident context was provided.

Base the investigation only on the supplied packet-derived evidence.

## AI Analyst Response

1) Primary technical finding

Direct observations
- The two packet captures are tightly time-aligned: overall median delta = 0.123 ms, mean = 0.118 ms, stddev = 0.062 ms, with deltas ranging ~[-0.194 ms, +0.327 ms].
- There is measurable packet reordering: 436 reordered_packets and 727 reordering_inversions across 18,697 matched packets (≈2.3% of matched packets involved in reordering events).
- The reordering is observed mainly in the 10.10.1.2 → 10.10.2.2 direction (17,361 matched packets) versus 10.10.2.2 → 10.10.1.2 (1,336 matched packets).
- The evidence labels reordering as “control_reordering_inversions” = 727 while payload_reordered_packets = 0 and payload_reordering_inversions = 0 (payload_reordering_matched = 17,318).

Interpretation / primary conclusion
- The capture timestamps are reliable and closely synchronized (sub-millisecond offsets), so the measured reorderings are unlikely to be explained by large clock skew or gross timestamping errors.
- There is a modest but non-negligible amount of packet reordering (≈2.3% of matched packets, 727 inversion events). This likely represents real packet-order changes on the network (seen as control-level reordering), not a pure global timebase mismatch.

2) Supporting evidence

Strong evidence
- Median/mean/stddev and min/max delta values (0.123 ms median, 0.118 ms mean, stddev 0.062 ms, min/max within ±0.33 ms) — supports the assertion that the two capture clocks are well-aligned and jitter is small.
- reordering_inversions = 727 and reordered_packets = 436 — direct counts of reordering events support the statement of observable reordering.
- control_reordering_inversions = 727 while payload_reordered_packets = 0 — indicates the reordering was detected at the “control” level (e.g., sequence/packet order metadata) and not at payload-matching logic (the data payloads did not appear reordered according to whatever payload algorithm was used).

Weaker / ambiguous items
- The asymmetry in direction counts (17,361 vs 1,336) tells us traffic was heavily one-way (more data in one direction) but does not by itself explain the cause of reordering.
- The meaning of payload_reordering_matched = 17,318 combined with payload_reordered_packets = 0 depends on the capture-analysis definitions (not provided). That makes interpretation of “payload vs control” reordering partially ambiguous.

3) Context assessment

Reported context
- No incident context was provided.

Assessment
- Not assessable. Because no operational reports, symptoms, or expected/undesired behavior were supplied, we cannot say whether the observed reordering is correlated with a user-facing incident or is within acceptable operating parameters for the environment.

4) Alternative explanations and uncertainty

Direct observations remain limited to the supplied summary statistics. Reasonable alternative explanations and measurement limitations include:

- Real network reordering (likely): ECMP, parallel paths, link-level load balancing, or switch/router internals can deliver packets out-of-order; this would produce control-level inversions consistent with what is seen.
- NIC/host offload and capture artifacts: features like TSO/GSO/LSO, GRO/LRO, or capture driver buffering can change packet ordering as seen by libpcap/tcpdump even if the on-wire order was different. Although the small timestamp deltas make a global clock problem unlikely, host-side packet coalescing or reassembly could create control-level inversion artifacts.
- Measurement/analysis definition ambiguity: the distinction between control_reordering and payload_reordering is not fully documented here. It’s possible payload-matching logic suppressed payload reorder counts (e.g., payloads identical or non-unique), making payload_reordered_packets = 0 not fully informative.
- Burstiness vs. steady-state: summary counts do not show whether reordering is clustered in bursts (e.g., during link change, routing update, or load-shift) or evenly distributed. The impact on TCP/application depends heavily on whether reordering is isolated or bursty.
- Asymmetric capture points: the two capture points may be located in different places (e.g., before/after a load-balancer) producing legitimate order differences—this is a topology-related explanation, not a clock problem.

Uncertainty
- We cannot prove root cause from these aggregate numbers alone. In particular, we cannot distinguish on-wire reordering from capture/host-side artifacts without packet-level details and capture configuration.

5) Recommended next investigative steps

Prioritize actions that distinguish on-wire reordering vs. capture artifacts and identify the network element responsible.

Immediate packet-level checks (required)
- Inspect raw packets around reordering events: correlate TCP sequence numbers, TCP flags (SYN/FIN/ACK), and retransmission indicators for the reordered packets to see whether TCP-level sequence progression matches the control reordering.
- Produce a time series: plot reordering events over time to see if reordering is bursty or continuous and check whether reordering correlates with specific flows or periods.
- Extract a small sample of reordered packets (pcap snippets) and compare hex payloads and sequence numbers between captures to determine whether the same physical packet was observed out-of-order or if packet modifications (e.g., segmentation) occurred.

Capture/configuration checks (to rule in/out host-side artifacts)
- Check capture host/NIC offload settings at each capture point (TSO/GSO/LSO, GRO/LRO) and disable them for a short test capture to see whether reordering persists.
- Verify capture tool timestamping method (kernel vs. hardware timestamps) and whether hardware timestamps are enabled/supported at both points.
- Confirm capture interface locations/topology: where are the two capture points relative to endpoints and network devices (before/after load balancer, in same switch, etc.)?

Network/path validation (to localize the source)
- If ECMP/load-balancing suspected: check forwarding tables, ECMP hashing, and whether flows are being split across multiple equal-cost paths through the network elements between 10.10.1.2 and 10.10.2.2.
- If a specific switch/router is suspected: enable per-flow counters on candidate devices, or mirror traffic at intermediate hops and capture to see where ordering changes first appear.
- Correlate with device logs/config changes: look for link flap, routing changes, or interface errors concurrent with any bursty reordering periods.

Application/TCP-level impact checks
- Run TCP analysis (e.g., tshark/wireshark expert info) on the flow(s) to see if duplicate ACKs, retransmits, or throughput drops coincide with the reorderings.

6) Short analyst summary

What the evidence shows
- The two packet captures are well synchronized (sub-ms median offset, small jitter), so timing-based measurement errors are unlikely. There is measurable packet reordering: 436 reordered packets and 727 inversion events across 18,697 matched packets (≈2.3%). Reordering is labeled as control-level (control_reordering_inversions = 727) while payload-level reordering counters are zero (meaningful interpretation depends on analysis definitions).

Does reported context align
- No reported incident context was provided, so alignment cannot be assessed.

What to check next
- Inspect packet-level sequence numbers and timestamps around reordering events, check capture/NIC offload and timestamping settings, examine ECMP/load-balancer behavior and intermediate device forwarding to identify whether reordering is on-wire or an artifact of capture/hosts. Prioritize small pcap extracts of reordered events and host NIC/capture configuration checks to discriminate competing explanations.

Direct observations vs. interpretations are summarized above. If you want, I can (A) extract and print a short list of the first N reordered packet tuples (timestamps, seq/ack, src/dst/ports) if you can provide the raw pcaps; or (B) give command snippets (tcpdump/tshark/ethtool) to collect the suggested diagnostic captures and settings.
