# Blind Scoring Packet: blind_003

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

Reported incident context:

No incident context was provided.

Base the investigation only on the supplied packet-derived evidence.

## AI Analyst Response

1) Primary technical finding

Direct observation:
- The correlated captures show a consistent, asymmetric per-packet timing difference between the two capture points plus a high rate of packet reordering.
  - Direction 10.10.1.2 → 10.10.2.2: median delta ≈ 51.33 ms.
  - Direction 10.10.2.2 → 10.10.1.2: median delta ≈ -0.006 ms (essentially zero).
  - Overall median delta ≈ 27.93 ms, mean ≈ 26.78 ms, stddev ≈ 27.52 ms.
- Reordering is substantial: 1,130 reordered packets and 1,057 reordering inversions among 3,118 matched packets (≈ 36% of matched packets involved in reordering).
- payload_reordered_packets = 1,092 and payload_reordering_matched = 1,585 (payload-aware reordering detection also shows high reordering).
- There are 85 packets seen only in capture A (exact_only_a = 85) and none only in B (exact_only_b = 0).

Primary conclusion (supported by the packet-derived evidence):
- The packet captures indicate (a) an asymmetric timing offset/delay affecting packets in the 10.10.1.2 → 10.10.2.2 direction (≈ +51 ms relative to the reverse), and (b) a high degree of packet reordering observed between the two capture points. Together these indicate either a network path phenomenon (asymmetric latency and reordering) or measurement/timestamping/capture artifacts at one or both capture points.

2) Supporting evidence

Strong evidence:
- Per-direction median deltas: 51.33 ms vs ~0 ms — strong indicator of asymmetry in observed packet timing between the two capture points.
- High counts of reordered packets and inversions (1,130 / 1,057) relative to total matched (3,118) — directly shows pervasive ordering differences between captures.
- Large spread in deltas: IQR ≈ 52.53 ms, stddev ≈ 27.52 ms, max delta ≈ 76.70 ms — supports that the timing differences are variable and not a single fixed offset.

Weaker / ambiguous evidence:
- exact_only_a = 85 (and exact_only_b = 0) indicates some packets only seen at A; this could be capture loss at B, packets generated locally at A, or post-capture filtering—additional context needed to interpret.
- Small negative minimum delta (-0.358 ms) and p25 near zero suggest some packets were seen at nearly the same time or with very small negative offsets; without absolute timestamp origin this doesn't prove which capture clock is leading/lagging.

3) Context assessment (reported context)

Reported context: none provided.

Assessment: not assessable from the supplied evidence.
- There is no operational or user-supplied incident description to compare against packet evidence. Therefore we cannot say whether the observed asymmetry/reordering corresponds to a reported outage, application impact, or expected behavior.

4) Alternative explanations and uncertainty

Direct evidence supports asymmetry and reordering, but the root cause cannot be determined from these measurements alone. Reasonable alternative explanations include:

Measurement/timestamping issues (high uncertainty):
- Clock offset, clock drift, or poor clock synchronization between capture hosts. A fixed or variable clock offset could create the observed per-direction median delta and add jitter to deltas.
- Timestamping artifacts from NIC/driver (software timestamps vs hardware timestamps) or interrupt coalescing causing apparent reordering and timing variability.
- Capture host overload, packet buffer drops, or mirrored port saturation altering order/times at one capture.

Network path phenomena:
- True network asymmetry: packets in 10.10.1.2→10.10.2.2 path having ~50 ms extra latency relative to reverse (e.g., asymmetric routing, queuing, or a longer/loaded path).
- Path-level reordering: ECMP/multi-path, load-balancer behavior, or device forwarding reordering causing many packets to take different links or be re-sequenced.
- Middlebox behavior: a firewall, load balancer, or WAN optimizer that reorders or buffers packets differently in one direction.

Specific items of uncertainty:
- Sign convention: the measurements give per-direction median_delta_ms values; these show asymmetry, but without absolute timestamp provenance we cannot definitively state which capture host clock is earlier vs later in absolute time.
- Whether reordered packets are seen reordered at the wire (network) or introduced by the capture process.
- Why 85 packets are only in A (loss at B vs generation at A vs capture filtering).

5) Recommended next investigative steps (prioritized)

A. Determine whether the timing asymmetry is a clock/timestamp problem
- Verify clock sync on both capture hosts (ntpq/chronyc status or PTP) and record offset. If clocks are unsynchronized or drifting, synchronize (or use hardware timestamping) and re-capture a short test trace.
- Inspect capture tool configuration: hardware timestamping enabled? driver/firmware versions? interrupt coalescing settings on NICs? Temporarily disable interrupt coalescing for a controlled test.

B. Correlate packet-level sequence information to distinguish reordering source
- Inspect TCP sequence numbers (or application-layer sequence IDs) for affected flows to determine whether packets are truly re-ordered on the wire (sequence numbers out-of-order) or only appear so due to timestamps.
- Examine retransmissions/duplicate acks/timestamps in TCP to see whether TCP endpoints observed and reacted to reordering (this helps show real on-wire reordering affecting endpoints).

C. Isolate capture topology and device behavior
- Confirm physical capture points: are captures on endpoints, taps, mirror ports, or inline devices? If spanning a switch mirror, check if the mirror port is congested or dropping.
- If possible, capture on endpoints (or on an additional tap) closer to the endpoints to localize where ordering changes occur (network vs capture host).

D. Reproduce with controlled test traffic
- Generate a single-flow test (constant-rate TCP or UDP with sequence numbers in payload) and capture simultaneously on both points with synchronized clocks to observe ordering and delay deterministically.
- Track whether 85 "only A" packets reappear in repeated tests; log packet loss and mirror capacity.

E. Network-level checks for path asymmetry or ECMP
- Check routing/forwarding tables, ECMP hashing, and load-balancer configuration for asymmetric paths between 10.10.1.2 and 10.10.2.2.
- Check interface counters on intermediate devices for overload, drops, or flaps.

F. Quick diagnostic checks
- Plot delta vs time and per-flow delta distribution to see if the 51 ms offset is stable or changes over the capture.
- Map reordered packets to flows to see if reordering is concentrated on certain flows (e.g., large transfers, same 5-tuple) which suggests ECMP or path-specific issues.

6) Short analyst summary

Direct observations: The correlated traces between 10.10.1.2 and 10.10.2.2 show a clear asymmetry in per-packet timing (median ~51 ms for 10.10.1.2→10.10.2.2 vs ~0 ms for the reverse) and a high rate of packet reordering (~36% of matched packets). 85 packets were only seen at capture A.

Interpretation/limits: These results indicate either a real network asymmetry and significant on-path reordering or capture/timestamping artifacts (unsynchronized clocks, NIC/timing issues, capture host overload, or mirroring problems). The evidence does not by itself identify which of these is the root cause.

Next checks: Verify clock synchronization and timestamping method on both capture hosts; examine TCP sequence numbers and retransmissions to confirm on-wire reordering; capture with synchronized clocks or at additional points (endpoints/taps) to localize whether the ordering/delay is network- or measurement-induced; check ECMP/load-balancer/router configuration for asymmetric paths.

Reported context: none provided — not assessable.
