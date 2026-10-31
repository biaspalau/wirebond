# Blind Scoring Packet: blind_014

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

1. Primary technical finding

Direct observation: The two correlated captures show a substantial, consistent per-direction timing asymmetry plus a high rate of packet reordering between the captures. Specifically, traffic from 10.10.1.2 → 10.10.2.2 has a median inter-capture delta (~51.3 ms) while traffic in the reverse direction has a median near 0 ms. Roughly 1,130 packets (≈36% of matched packets) are reported as reordered by the correlation tool, with payload-based reordering metrics consistent with this.

Interpretation: The evidence supports that packets appear in different order and with a consistent one-way timing offset in one direction. This could be due to true in-network packet reordering (e.g., ECMP/load-balancing, parallel paths) or it could be an artifact of capture-timestamp differences (unsynchronized clocks, buffering, or asymmetric capture delays). The packet evidence alone does not uniquely identify which.

2. Supporting evidence

Direct observations from the supplied measurements (strong → weaker):

Strong/clear evidence
- matched = 3,118 of 3,203 eligible packets (high correlation coverage).
- directions:
  - 10.10.1.2 → 10.10.2.2: matched 1,637, median_delta_ms = 51.32699 ms, only_a = 85 (packets seen only in A).
  - 10.10.2.2 → 10.10.1.2: matched 1,481, median_delta_ms = -0.00596 ms.
- overall median_delta_ms = 27.9289 ms, mean = 26.7798 ms, stddev = 27.5217 ms (shows substantial skew and spread).
- reordered_packets = 1,130 and reordering_inversions = 1,057 (large and non-trivial).
- payload_reordering_matched = 1,585; payload_reordered_packets = 1,092; payload_reordering_inversions = 1,029 (payload matching indicates the same packets present but in a different order between captures).

Weaker / ambiguous observations
- min_delta_ms = -0.3581 ms and p25 ≈ -0.005 ms (small negative values) — some packets timestamp earlier in B than A, but magnitudes are tiny compared to the 51 ms median for one direction.
- control_reordering_inversions = 20 (small), reconciled/unresolved counts are small (81 reconciled_a, 4 unresolved_a), indicating most packets were correlatable.

How these support the conclusion
- The large count of reordered packets together with payload-level reordering counts shows the same packets were observed in both captures but the order differs substantially.
- The large and consistent positive median delta for one direction (51 ms) versus near-zero for the other direction is strong evidence of an asymmetry in per-direction capture timing or path delay that correlates with the observed reordering.

3. Context assessment

Reported context: "No incident context was provided."

Assessment: Not assessable. There is no reported operational context to compare to the packet evidence. Nothing to support, partially support, or contradict because no contextual claims were supplied.

4. Alternative explanations and uncertainty

Possible explanations consistent with the measurements
- Unsynchronized or asymmetric capture timestamps:
  - One capture host (likely on the 10.10.1.2 side) may have a clock offset or buffering/delay that shifts timestamps for packets in that direction by ~50 ms, producing apparent reordering when correlating with the other capture.
  - Per-direction capture path differences (e.g., software-based capture on one host delayed for transmit vs receive) could produce a direction-dependent timestamp bias.
- Real network reordering:
  - Packets were actually reordered in transit (ECMP, parallel links with different delays, packet replication and late-arrival path) producing differing arrival order at the two capture points.
- Mixed cause:
  - A moderate real reordering combined with capture-timestamp asymmetry could produce the observed magnitude and counts.
- Measurement limitations:
  - The correlation tool’s delta sign convention is not supplied here; interpreting which capture leads may require confirming delta definition.
  - The measurement uses only two capture points; without a synchronized timebase or a third vantage point we cannot definitively separate timestamp artifacts from in-flight reordering.
  - The p95 and max delta values (~71 ms and ~76.7 ms) and large stddev show variability; not all packets follow the median offset, so behavior is not perfectly deterministic.

What the evidence does not prove
- It does not prove which side or network element introduced reordering.
- It does not prove whether TCP-level retransmits or application impact occurred (no retransmit/ACK metrics provided).
- It does not prove a capture-system fault vs a network path fault without additional validation.

5. Recommended next investigative steps (prioritized)

1) Verify capture host clocks and timestamping
   - Check NTP/PTP status and drift on both capture hosts; record offset between the two hosts.
   - Confirm whether hardware timestamping was enabled and whether the captures used the same timestamp resolution and reference clock.
   - If clocks are not synchronized, re-run captures with clock sync or apply measured clock offset correction and re-run the correlation.

2) Reproduce with synchronized timebase or single mirrored capture
   - Re-capture traffic using synchronized hosts (PTP or tightly synchronized NTP) or capture from a network TAP that feeds the same capture device for both sides to eliminate cross-host timestamp differences.
   - If possible, capture at a single device that sees both directions to remove inter-capture timing issues.

3) Inspect TCP-level indicators in the current captures
   - Examine TCP sequence numbers, ACK patterns, duplicate ACKs, and retransmissions for flows that show reordering to see whether reordering produced visible protocol-layer impacts.
   - Check whether reordering correlates with any flow-level performance degradation (increased RTT, retransmits).

4) Examine per-flow and per-packet timelines
   - Plot per-flow per-packet arrival order at each capture and compare sequence numbers to decide whether order changed in flight or is merely a timestamp shift.
   - Compute one-way-delay distributions per direction after applying any measured clock offset to determine if the 51 ms is a persistent path delay or a capture offset.

5) Investigate in-network devices
   - Check routers/switches along the path for ECMP/load balancing configuration, interface errors, or recent changes.
   - Check for parallel links, asymmetric routing, or load balancer behavior that could cause reordering.

6) If reordering confirmed in-network
   - Narrow down by adding an intermediate capture (third vantage point) or selectively capturing on suspected devices to localize where ordering diverges.

6. Short analyst summary

What the evidence shows
- Two correlated captures exhibit a substantial per-direction timing asymmetry (median ~51 ms for 10.10.1.2 → 10.10.2.2, near-zero in reverse) and a high rate of packet reordering (≈1,130 reordered packets, payload-based reordering metrics consistent).

Does reported context align
- No reported incident context was provided; alignment is not assessable.

What to check next
- First verify capture clock synchronization and timestamping method; re-run correlation after correcting clocks or using a single mirrored capture. Concurrently inspect TCP-level signs of impact (dupACKs/retransmits) and investigate possible ECMP/load-balancing or asymmetric path causes if reordering is confirmed to be in-network.

Direct observations, interpretations, and reported context (separated)
- Direct observations: numbers and statistics quoted above (matched counts, median deltas, reordered_packets, payload_reordering metrics, etc.).
- Interpretations/hypotheses: timing asymmetry may be a capture-timestamp artifact OR real one-way delay in network; reordering may be real or a consequence of timestamp bias.
- Reported context: none provided (not assessable).
