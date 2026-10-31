# Blind Scoring Packet: blind_025

Case ID: case_083

## Model-Facing Case Input

CASE IDENTIFIER

case_083

PACKET-DERIVED EVIDENCE

The following values are deterministic measurements derived from
correlation of two packet captures.

{
  "evidence_schema_version": "1.0",
  "case_id": "case_083",
  "evidence_type": "packet-derived deterministic measurements",
  "measurement_scope": "Measurements produced from correlation of two packet captures. No configured-fault label, ground truth, or ranked diagnostic finding is included.",
  "measurements": {
    "target_ip": null,
    "exact_matched": 3118,
    "exact_only_a": 85,
    "exact_only_b": 0,
    "eligible_a": 3203,
    "eligible_b": 3118,
    "unresolved_a": 4,
    "unresolved_b": 0,
    "reconciled_a": 81,
    "reconciled_b": 0,
    "interior_unresolved_a": 1,
    "interior_unresolved_b": 0,
    "boundary_unresolved_a": 3,
    "boundary_unresolved_b": 0,
    "median_delta_ms": 27.928948402404785,
    "mean_delta_ms": 26.77977719774913,
    "stddev_delta_ms": 27.521733186787703,
    "p25_delta_ms": -0.0050067901611328125,
    "p75_delta_ms": 52.52540111541748,
    "p95_delta_ms": 71.11722230911252,
    "iqr_delta_ms": 52.53040790557861,
    "min_delta_ms": -0.3581047058105469,
    "max_delta_ms": 76.70211791992188,
    "reordered_packets": 1130,
    "reordering_inversions": 1057,
    "payload_reordering_matched": 1585,
    "payload_reordered_packets": 1092,
    "payload_reordering_inversions": 1029,
    "control_reordering_inversions": 20,
    "directions": [
      {
        "src_ip": "10.10.1.2",
        "dst_ip": "10.10.2.2",
        "matched": 1637,
        "only_a": 85,
        "only_b": 0,
        "median_delta_ms": 51.32699012756348
      },
      {
        "src_ip": "10.10.2.2",
        "dst_ip": "10.10.1.2",
        "matched": 1481,
        "only_a": 0,
        "only_b": 0,
        "median_delta_ms": -0.0059604644775390625
      }
    ]
  }
}

REPORTED INCIDENT CONTEXT

Reported incident context (not independently verified):

Users report slow application behavior, but the network path is believed to
be stable.

The current working theory is that receiver-side or application processing
is responsible for the slowdown rather than packet loss or variable network
timing.

## AI Analyst Response

1) Primary technical finding

Direct observation (packet-derived): The correlated captures show large amounts of packet reordering (1130 reordered packets / 3118 matched ≈ 36%) and a pronounced directional timing asymmetry: packets with src=10.10.1.2 → dst=10.10.2.2 have a median delta ≈ +51.33 ms while the reverse direction has a median delta ≈ -0.00596 ms (effectively zero).

Interpretation / most important conclusion: The packet evidence points to network-level anomalies — significant packet reordering and a substantial one-way timing difference in the 10.10.1.2→10.10.2.2 direction — that are plausibly contributing to the reported application slowness. This is not consistent with a completely “stable” network path; network behavior (reordering and asymmetric delay) is a likely factor. There is remaining uncertainty (see section 4), so this is a leading hypothesis, not a proven root cause.

2) Supporting evidence

Direct observations from the supplied measurements
- Overall matched packets: 3118 exact_matched.
- Reordering:
  - reordered_packets: 1130
  - reordering_inversions: 1057
  - payload_reordered_packets: 1092
  - payload_reordering_inversions: 1029
  - control_reordering_inversions: 20
  => Reordering is large and is predominantly payload-level (i.e., data packets are out of order).
- Timing statistics:
  - median_delta_ms (overall): 27.93 ms; mean 26.78 ms; stddev 27.52 ms.
  - direction 10.10.1.2 → 10.10.2.2: matched 1637, median_delta_ms = 51.32699 ms.
  - direction 10.10.2.2 → 10.10.1.2: matched 1481, median_delta_ms = -0.00596 ms.
  - distribution shows wide spread (p25 ≈ -0.005 ms, p75 ≈ 52.53 ms, p95 ≈ 71.12 ms).
- Eligible/missing packets: eligible_a 3203, eligible_b 3118, exact_only_a 85, exact_only_b 0 (small set of unmatched packets on A).

Why this supports the conclusion
- The reordering rate is large relative to matched traffic (≈36%), which is high enough to affect TCP: out-of-order delivery can trigger duplicate ACKs, spurious retransmits, and reduced throughput.
- The asymmetric median delta (~51 ms one-way in A→B but near 0 in B→A) indicates a consistent directional timing difference rather than only random jitter; that can impact application-perceived latency in one direction more than the other.

Weaker / ambiguous points
- The raw delta measurements alone do not state the absolute clock alignment or the capture points; interpretation of one-way delay vs. clock offset requires knowing where each capture was taken and whether clocks are synchronized.
- There are 85 packets seen only on capture A; a small number but worth investigating for potential drops or capture placement differences.

3) Context assessment (reported incident context separated)

Reported context (not independently verified): Users report slow application behavior; current working theory: receiver-side or application processing is responsible; network path believed to be stable.

Assessment vs. packet evidence
- “Network path is stable”: contradicted by the packet-derived evidence. The significant packet reordering and pronounced directional timing asymmetry are network-level signs inconsistent with a stable, in-order path.
- “Receiver-side or application processing is responsible”: partially supported/possible but not proven. The evidence shows network anomalies that could themselves cause application slowdown (for example, TCP performance degradation due to reordering). The packet evidence does not rule out receiver/app problems — they could coexist or amplify the effect — but the working theory that the network is stable is not supported.

4) Alternative explanations and uncertainty

Measurement limitations and alternative causes
- Unsynchronized capture clocks or variable clock skew: If capture A and B clocks are not properly synchronized, deltas can be biased. However, a simple constant clock offset would show up similarly in both directions; the strong asymmetry (≈51 ms vs ≈0 ms) argues against a pure constant offset and instead suggests real directional timing or asymmetric capture placement.
- Capture point placement differences: If one capture is located close to the sender and the other close to the receiver for one flow direction, apparent one-way delay differences can result without the network being “slow” in the path sense.
- NIC/host artifacts: NIC features (RSS, multiqueue ordering differences, LRO/GRO, virtualization host vSwitch behavior) can cause packets to be presented out-of-order at the capture point or produce reordering at the host that looks like network reordering.
- ECMP / multipath routing / load-balancer behavior: Per-packet or per-flow hashing changes can cause out-of-order delivery across parallel paths with different latencies.
- Correlation algorithm / capture loss artifacts: The correlation reported many payload reordering matches; if the correlation logic or capture merging introduced artifacts, reordering counts could be inflated (less likely given payload-level counts).
- No direct evidence of packet loss or retransmits is provided in these measurements; we cannot confirm retransmission-induced slowdown without higher-layer (TCP) sequence/ACK analysis.

5) Recommended next investigative steps (prioritized, specific)

Immediate checks to distinguish causes
1. Verify capture clocks and capture points
   - Confirm whether the two capture hosts had synchronized clocks (NTP/PTP) at the time of capture. If not synchronized, re-run with synced clocks or correct timestamps.
   - Document physical/logical capture points (which host/interface each capture represents).
2. Capture on endpoints
   - Collect packet captures on both application endpoints (host-local capture) with hardware timestamps if available. This will confirm whether reordering and one-way delay appear at hosts (real network behavior) or are artifacts of taps/monitoring points.
3. Inspect TCP sequence/ACK behavior
   - Analyze TCP sequence numbers and ACKs in the captures for duplicate ACKs, retransmissions, spurious retransmits, and reduced congestion window events. That will show whether the reordering is causing TCP performance degradation.
4. Check host NIC and OS offloads
   - On both endpoints, inspect NIC offload settings (GRO/LRO, TSO, checksum offload), multiqueue/RSS configuration, and driver/firmware versions. Disable offloads temporarily to see if reordering disappears.
5. Investigate network devices for multipath or load-balancing
   - Check switch/router configurations for ECMP/flow-hashing or active-active links that could interleave packets across unequal-latency paths. Review interface counters for drops, errors, or flaps.
6. Active tests
   - Run controlled tests (ping with timestamp/one-way measurement if possible, iperf/iperf3 TCP/UDP tests) in both directions to measure latency, jitter, and throughput under repeatable conditions.
7. Application and host metrics
   - Collect application-level timing logs, socket-level recv timestamps, and CPU/memory usage on endpoints to assess whether application-side processing delays co-occur with packet reordering/arrival patterns.
8. If needed, broaden capture (or use hardware timestamping)
   - Use hardware timestamping on NICs or packet broker with timestamp support to reduce timestamp uncertainty.

6) Short analyst summary

What the evidence shows: The correlated captures reveal high packet reordering (≈36% of matched packets) and a pronounced directional timing asymmetry: median ≈51 ms for traffic from 10.10.1.2→10.10.2.2 versus ≈0 ms in the reverse direction. These are network-level anomalies that can cause TCP/application slowdown.

Does the reported context align: The evidence contradicts the claim that the network path is stable. It does not confirm that the slowdown is purely receiver/application-side; instead it points to network behavior that could be a root or contributing cause.

Next checks to resolve ambiguity: Verify capture clock sync and capture placement, collect endpoint-local captures (hardware timestamps if available), analyze TCP sequence/ACKs for retransmissions/duplicate ACKs, inspect NIC offloads and network ECMP/load-balancing settings, and run targeted active tests (one-way latency and throughput) to confirm whether reordering and asymmetric latency are visible at endpoints.
