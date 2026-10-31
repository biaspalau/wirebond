# Blind Scoring Packet: blind_020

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

Direct observations (packet-derived evidence)
- Two correlated captures show a consistent, direction-dependent timing difference: packets from 10.10.1.2 -> 10.10.2.2 have a median delta ≈ 51.3 ms, while packets in the reverse direction have a median delta ≈ -0.006 ms.
- There is substantial per-packet timing variability: overall median delta ≈ 27.93 ms, mean ≈ 26.78 ms, stddev ≈ 27.52 ms, p95 ≈ 71.12 ms.
- A large fraction of packets were seen as reordered between the two captures: 1130 reordered_packets with 1057 reordering_inversions (payload_reordered_packets 1092, payload_reordering_inversions 1029).
- Matched packet pairs are numerous (3118), with very few unmatched in capture B (exact_only_b = 0) and 85 only-in-A packets.

Interpretation / primary conclusion
- The packet-derived evidence indicates a meaningful and asymmetric difference in observed packet timestamps between the two capture points plus significant packet reordering. This shows the measured network timing between the two capture points is not uniformly stable — there is nontrivial one-way delta and jitter in at least one direction and substantial ordering differences between capture points.
- The evidence does NOT strongly support “no network timing variability” as a working assumption. At minimum, the captures show timing differences and reordering that could cause or contribute to perceived application slowness.

2) Supporting evidence

Strong / direct support
- Directional median deltas: 10.10.1.2→10.10.2.2 median_delta_ms = 51.32699012756348 (strong indicator of a systematic time difference or extra delay in that direction).
- Opposite direction median ≈ -0.006 ms (shows the effect is asymmetric, not a symmetric RTT change).
- High variance measures: stddev_delta_ms = 27.5217 ms, p95_delta_ms = 71.1172 ms (shows bursts/large jitter on some packets).
- Reordering metrics: reordered_packets = 1130 and reordering_inversions = 1057 (large amount of reordering seen between capture points).

Weaker / ambiguous observations
- exact_only_a = 85 (some packets appear only at one capture) — small but could be due to capture loss, filtering, or measurement window differences.
- overall matched = 3118 (good coverage), which gives confidence in the statistical signals, but does not alone identify root cause.

3) Context assessment (reported incident context)

Reported context (unverified)
- Users report slow application behavior.
- Working theory: slowdown is receiver-side or application processing rather than packet loss or variable network timing; network path believed stable.

Assessment
- The packet evidence partly contradicts the “network path is stable / no variable network timing” part of the reported context. Measured one-way timing asymmetry and significant jitter/reordering indicate network timing variability between the capture points.
- The evidence does not prove the application or receiver-side processing is not a contributor. Packet captures alone cannot measure CPU/application processing time on endpoints.

Stated explicitly: the network-stable claim is contradicted by the captured timing and reordering measurements; the “receiver-side only” working theory is not supported by the packet evidence and remains plausible but unproven.

4) Alternative explanations and uncertainty

Key alternatives and measurement limitations
- Unsynchronized capture clocks: a fixed clock offset or intermittent clock drift/jitter between the two capture devices can produce a constant or variable delta and apparent reordering. The directional ~51 ms median could be a clock offset (constant) or actual added one-way delay.
- Capture point placement and buffering: captures at different points in the path (e.g., one on a host and one on a switch) can see different capture delays, and capture-host load (interrupt coalescing, packet capture batching) can create apparent latency and reordering.
- Actual network behavior: the measured asymmetry and jitter might be genuine (queuing, asymmetric routing, link-layer retransmit, or middlebox buffering) causing perceptible application slowdown.
- Measurement correlation artifacts: payload reordering and control reordering counts are high — some of this could be correlation algorithm artifacts where captures see different micro-ordering because of timestamp resolution or batching.

Uncertainty
- The evidence cannot distinguish between clock synchronization error and genuine one-way network delay variability without independent clock synchronization data or hardware timestamps.
- The captures show reordering but do not identify whether reordering originates in the network, capture host, or correlation algorithm.

5) Recommended next investigative steps (prioritized to disambiguate causes)

Immediate validation (to separate clock/capture issues from real network effects)
1. Verify capture-clock sync and timestamping:
   - Check capture hosts for NTP/PTP state and logs, or whether hardware timestamps were used.
   - If possible, re-run captures with known-synchronized clocks or hardware timestamping (PTP or NIC hardware ts) to measure true one-way delays.
2. Reproduce a focused test with low-noise conditions:
   - Generate a controlled flow (iperf3 or repeated small pings) and capture at both points simultaneously after ensuring clocks are synchronized. Measure one-way delay, jitter, and ordering again.
3. Inspect capture host performance and settings:
   - Check CPU usage, interrupt coalescing, NIC offloads, and packet capture buffer drops on the capture-hosts to rule out host-induced timestamping/reordering.

Network and application correlation steps
4. Check network device counters and configuration:
   - Review switch/router interface counters for drops, errors, queue drops, and any asymmetric shaping/QoS on ports involved.
   - Check for middlebox behavior (firewall, load-balancer) that could add buffering in one direction.
5. Endpoint/application checks:
   - Collect server and client application logs showing processing times and queueing latency.
   - On endpoints, measure application-side processing latency and compare to per-packet delays (once capture clocks are validated).
6. Additional packet analysis:
   - Correlate TCP sequence/ack timing to see if reordering/retransmits occur and if they align with the timing spikes (p95), indicating retransmit-induced delays.
   - Inspect packets around the largest delta and reordering events to see if they coincide with large gaps, TCP retransmits, or SACKs.

6) Short analyst summary

What the evidence shows
- Captures show a significant, asymmetric timestamp delta (≈51 ms in one direction, ~0 in the other), nontrivial jitter (p95 ≈ 71 ms), and a large amount of packet reordering between capture points.

How that aligns with reported context
- This contradicts the claim that the network path is stable and that only receiver/application processing is responsible. The packet evidence reveals measurable network-timing variability or capture/timestamping issues that could contribute to the observed slow application behavior. However, it does not rule out endpoint/application contributions.

What to check next
- First, validate capture-clock synchronization and eliminate capture-host induced artifacts (CPU load, NIC coalescing). Then, re-run synchronized captures or focused tests to determine whether the observed deltas and reordering are genuine network effects. In parallel, check network device counters and endpoint/application logs to attribute delay to network vs. application processing.

Final caution
- Correlation between timing/reordering and user-observed slowness is plausible but not definitive from these captures alone; follow the prioritized steps above to distinguish measurement artifacts from real network impairment.
