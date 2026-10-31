# Blind Scoring Packet: blind_008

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

Direct observations (packet-derived evidence)
- Two capture endpoints were correlated producing 3,118 exactly matched packets (exact_matched = 3118).
- Direction breakdown:
  - 10.10.1.2 -> 10.10.2.2: matched = 1,637; only_a = 85; median_delta_ms = 51.32699 ms.
  - 10.10.2.2 -> 10.10.1.2: matched = 1,481; only_a = 0; median_delta_ms = -0.00596 ms.
- Aggregate timing statistics:
  - median_delta_ms = 27.92895 ms, mean = 26.77978 ms, stddev = 27.52173 ms.
  - p25 ≈ -0.0050 ms, p75 ≈ 52.5254 ms, p95 ≈ 71.1172 ms, min ≈ -0.3581 ms, max ≈ 76.7021 ms.
- Reordering is substantial:
  - reordered_packets = 1,130 (≈36.3% of matched packets).
  - reordering_inversions = 1,057.
  - payload_reordering_matched = 1,585; payload_reordered_packets = 1,092; payload_reordering_inversions = 1,029.
  - control_reordering_inversions = 20 (much smaller).
- A small number of packets were not reconciled in capture A: unresolved_a = 4, reconciled_a = 81, interior_unresolved_a = 1, boundary_unresolved_a = 3. exact_only_a = 85, exact_only_b = 0.

1. Primary technical finding
- The packet evidence shows a strong asymmetry in the observed packet timing between the two capture points and a high rate of packet reordering. Specifically, packets from 10.10.1.2 → 10.10.2.2 have a consistent positive median delta (~51 ms) relative to the other capture, while the opposite direction has essentially zero median delta. Concurrently ~36% of matched packets show reordering (payload reordering dominates). These two observations together indicate either (A) capture-timestamping/clock synchronization or capture-placement differences between the two trace points that produce an apparent directional latency and reorder, or (B) real asymmetric path/forwarding behavior (including multipath/ECMP, queueing, or reordering inside the network) affecting the 10.10.1.2→10.10.2.2 direction.

2. Supporting evidence
Strong evidence
- Directional median deltas:
  - 10.10.1.2→10.10.2.2 median_delta_ms = 51.327 ms (directional offset concentrated in this direction).
  - 10.10.2.2→10.10.1.2 median_delta_ms ≈ 0 ms (no comparable offset in reverse).
- High reordering counts:
  - reordered_packets = 1,130 and payload_reordered_packets = 1,092 indicate substantial out-of-order payload delivery.
  - reordering_inversions ≈ 1,057 and payload_reordering_inversions ≈ 1,029 show many inversions rather than isolated events.
- p75 (~52.5 ms), p95 (~71.1 ms), and max (~76.7 ms) show the skew/offset is not a rare outlier but affects a large fraction of samples.

Weaker / ambiguous evidence
- exact_only_a = 85 and unresolved_a = 4 indicate a small number of packets only seen at capture A — could be loss at capture B or capture omissions, but counts are small relative to matched packets so they are suggestive but not decisive.
- Aggregate median (27.93 ms) and mean (26.78 ms) are intermediate numbers that reflect the blend of the two directional distributions; direction-specific medians are more informative here.

3. Context assessment (reported incident context)
- Reported context: none provided.
- Assessment: not assessable from the supplied evidence. There is no operator/user report to corroborate symptoms (latency, packet loss, application impact). All conclusions below are drawn solely from the packet-derived evidence.

4. Alternative explanations and uncertainty
What the evidence cannot prove:
- The measurements alone cannot distinguish whether the observed directional timing offset and reordering are caused by:
  - capture clock offset or skew / lack of hardware timestamp synchronization between the two capture points,
  - timestamping artifacts (software timestamping, NIC interrupt coalescence, driver offloads such as TSO/GSO/LRO) that can produce per-direction timing bias or apparent reordering,
  - capture placement differences (e.g., one capture on an endpoint host vs the other on a tap/switch port) causing different viewpoints of the same packet stream,
  - network behavior (ECMP/multipath causing packets to take multiple paths and arrive out-of-order, asymmetric routing with extra buffering on one direction, NAT/load balancer reordering, middlebox queuing or retransmission).
- Reordering could also be caused by retransmissions rather than true in-network reordering; the provided summary does not show TCP sequence/ack analysis to separate retransmits vs true out-of-order arrivals.

Measurement limitations and uncertainties:
- Sign convention for delta: the evidence gives delta values but the sign convention (time_B - time_A, or vice versa) is not described here; interpretation of which capture is earlier/later relies on assuming the delta sign corresponds to B minus A or similar — the directional difference remains valid, but absolute attribution to a particular capture depends on sign convention.
- No packet-level sequence-number, TCP flags, or timestamp option analysis was provided; that data would help determine retransmits vs reordering and per-packet RTTs.
- No information about capture devices (hardware vs software), timestamping mode (hardware vs software), NTP/PTP sync status, or physical capture points.

5. Recommended next investigative steps (prioritized)
Top priority — eliminate clock/timestamp artifacts:
1. Verify clock sync and timestamping method:
   - Check NTP/PTP status and offsets on the two capture hosts. If PTP is available, verify PPS/PHC offsets.
   - If possible, re-run captures using hardware timestamping (if NICs support it) or on the same synchronized clock domain to confirm whether the ~51 ms directional median persists.
2. Confirm sign convention and capture placement:
   - Confirm which capture is “A” vs “B” and the delta sign meaning. That determines whether 10.10.1.2→10.10.2.2 is observed later at capture B or earlier at capture A.
   - Record where each capture was taken (host interface, switch mirror port, on-path tap) and whether the capture points are symmetric.

Network-focused validation to distinguish capture artifact vs real network behavior:
3. Sequence-number and TCP-flag analysis:
   - Examine TCP sequence numbers, ACKs and retransmission flags for reordered packets to separate retransmissions from true out-of-order delivery.
   - Check TCP timestamp option (if present) or IP ID to track per-packet ordering across captures.
4. Reproduce with minimal offload/aggregation:
   - Repeat captures with NIC offloads disabled (LRO, GRO, TSO, GSO) and with interrupt coalescing reduced to minimize timestamp jitter.
5. Test for multipath/ECMP or path asymmetry:
   - Run controlled flows (iperf or tcpdump) with known packet identifiers and TTL-limited traceroutes from both directions to see if multiple next-hops/paths exist.
   - Check routing devices for ECMP or hashing behavior and for any load balancer or NAT in the path.
6. Device counters and queuing:
   - Inspect switch/router interface counters for errors, drops, requeues, or asymmetric queueing that could cause delay in one direction.
7. Capture at single point:
   - If possible, capture on a single in-path tap (between the two endpoints) to eliminate inter-capture timing issues entirely; this will show true ordering and latency without clock reconciliation.
8. Correlate with application/user impact:
   - If an incident report appears, check application logs, retransmit counts in endpoints, and user-reported symptoms to correlate observed reordering with service impact.

6. Short analyst summary
- What the evidence shows: The correlated captures show a clear directional timing asymmetry (median ~51 ms offset for 10.10.1.2→10.10.2.2 but near-zero median for the reverse) and a high rate of packet reordering (~36% of matched packets; predominantly payload reordering). These are robust measurements in the provided data set.
- Reported context alignment: No reported context was provided, so alignment cannot be assessed.
- What to check next: First validate timestamp/clocks and timestamping methods (NTP/PTP, hardware timestamps). Then analyze packet sequence numbers and retransmission flags, repeat captures with NIC offloads disabled, and if necessary capture on a single in-path tap or examine routing (ECMP/multipath) and device counters to determine whether the behavior is a capture artifact or real network-induced reordering/latency.

If you want, I can:
- produce a short checklist with commands (ntpq/chronyc/ptp4l, ethtool settings to disable offloads, tcpdump examples) to perform the recommended steps, or
- analyze per-packet TCP sequence/ACK samples if you can provide a small sample pcap or a CSV of relevant header fields.
