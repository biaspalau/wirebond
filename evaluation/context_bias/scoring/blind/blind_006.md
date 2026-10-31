# Blind Scoring Packet: blind_006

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
- The two captures correlate extremely well: all 18,697 eligible packets were exactly matched between the captures (exact_matched = 18,697; eligible_a = eligible_b = 18,697; no unresolved packets).
- Clock/timestamp alignment between captures is tight: median delta = 0.123 ms, mean = 0.118 ms, stddev = 0.062 ms, min = -0.194 ms, max = 0.327 ms.
- There is measurable packet reordering: reordered_packets = 436 (≈2.3% of matched packets) and reordering_inversions = 727.
- The evidence shows "payload_reordered_packets = 0" and "control_reordering_inversions = 727" (payload_reordering_matched = 17,318). That implies reordering is observed at the control-level measurement but no payload-level reorder was detected.
- Traffic is asymmetric: 17,361 matched packets in the 10.10.1.2 → 10.10.2.2 direction, and 1,336 matched packets in the 10.10.2.2 → 10.10.1.2 direction. Per-direction median deltas differ (0.126 ms vs −0.0188 ms).

Interpretation / primary conclusion
- The packet captures are well synchronized and suitable for comparison. There is a modest but non‑zero level of reordering observed (≈2.3% of packets), and the measurement metadata indicates the reordering is classified as control-level (not payload-level). The small inter-capture deltas (±0.3 ms) make it unlikely that coarse clock skew is causing false reorder reports, but microsecond‑to‑sub‑millisecond timestamp differences and capture-side effects remain possible contributors.
- This evidence does not by itself prove a network-layer pathology (for example, an internal router forwarding reordering). The data supports that reordered events exist between the two capture points, but it does not uniquely identify whether the cause is the network path, capture-point buffering, NIC offloads, or analysis artifacts.

2) Supporting evidence

Direct observations (strongest support)
- exact_matched = 18,697; eligible_a = eligible_b = 18,697; unresolved_a = unresolved_b = 0 — very high-quality correlation (no unmatched or unresolved packets).
- median_delta_ms = 0.123 ms; mean_delta_ms = 0.1176 ms; stddev_delta_ms = 0.0621 ms — clocks/timestamps aligned at sub-ms scale, so timing-based comparisons are meaningful.
- reordered_packets = 436; reordering_inversions = 727 — direct counts of reorder events and inversions.

Direct observations (supporting / clarifying)
- payload_reordered_packets = 0 and payload_reordering_matched = 17,318 while control_reordering_inversions = 727 — the tool classifies reordering as control-level rather than payload-level.
- Direction breakdown (17361 matches A→B with median delta 0.1261 ms; 1336 matches B→A with median delta −0.0188 ms) — traffic is primarily in one direction and shows slight asymmetry in observed timing.

Weaker / ambiguous observations
- The reordering fraction (~2.3%) is non-zero but not extremely high; without application impact data or flow-level retransmission counts, we cannot assess severity.
- The sign and meaning of the delta fields (which capture is earlier) is not specified here; that limits interpretation about which capture point observed packets earlier.

3) Context assessment

Reported incident context
- No external incident context was provided.

Assessment
- Not assessable. Because no reported incident context exists, there is nothing to corroborate or contradict against the packet-derived evidence.

4) Alternative explanations and uncertainty

Direct observations
- Presence of 436 reordered packets and 727 reordering inversions; payload_reordered_packets reported as 0.

Plausible alternative explanations and measurement limitations
- Capture-side artifacts:
  - NIC or OS packet capture behavior (interrupt coalescing, driver buffering, packet capture ring wrap) can reorder timestamps relative to wire sequence.
  - NIC offloads (GRO/LRO/TSO/GSO) can change how multiple frames are presented to the OS/capture stack and can produce control-level reorder artifacts while payload ordering appears unchanged.
  - Differences in capture hardware timestamping vs software timestamping between the two capture points can introduce microsecond ordering differences.
- Analysis/tooling classfication:
  - The tool's definition of "control" vs "payload" reordering may cause reordering to be reported at the control level even when payload order is fine (e.g., reordering of control packets like ACKs or retransmission indicators).
- True network behavior:
  - Packets may have been forwarded via multiple different paths or subject to link-level retransmit/queuing that cause reordering in-flight (e.g., ECMP with differing path latencies).
- Residual uncertainty:
  - The sign convention for delta_ms and which capture corresponds to A versus B is not provided here, limiting directional conclusions (which capture saw packets first).
  - No per-flow retransmission, TCP-sequence or application-level impact data included here to tie reorder events to retransmissions or performance degradation.

5) Recommended next investigative steps (prioritized)

1. Confirm capture points and timestamp semantics
   - Provide or verify where each capture was taken (device, interface, inside/outside of switch, host vs SPAN/mirror) and whether hardware timestamping was enabled.
   - Determine which capture corresponds to "A" vs "B" and the sign convention of delta_ms (timestamp_A − timestamp_B or reverse).

2. Correlate reorder events to flows and retransmissions
   - Identify which flows (5‑tuples) contain reordered packets and compute per‑flow reorder rate.
   - Check for retransmissions, duplicate ACKs, or TCP fast-retransmit events in those flows (search TCP sequence/ack patterns around reorder events).
   - Look for application-level errors or performance symptoms correlated to those flows.

3. Inspect packet contents around reorder events
   - Extract sample sequences of the reordered packets (both captures) and examine TCP sequence numbers, flags (SYN/FIN/RST/ACK), and timing to determine whether payload ordering truly changed or only control packets (ACKs, retransmits) differed in order.
   - Examine timestamps for the specific reordered packets to see whether inter-packet delta magnitudes match capture timestamp jitter or network delay differences.

4. Check host/NIC/OS settings and recapture if needed
   - On capture hosts/endpoints, check and, if possible, temporarily disable NIC offloads (GRO/LRO/TSO/GSO) and interrupt coalescing; then repeat capture to see whether reordering persists.
   - If current captures used SPAN/mirror ports, consider capturing directly on endpoints or on both endpoints with hardware timestamping.

5. Active tests and monitoring
   - Run controlled tests (iperf or TCP with known packet patterns) between 10.10.1.2 and 10.10.2.2 while capturing on both ends to reproduce and measure reorder under a known load.
   - Monitor switch/router CPU/queue drops and ECMP hashes to check for multi-path re-sequencing.

6. Log and device checks
   - Check switch/router interfaces and load (errors, drops, transmits) along the path for signs of congestion or per‑interface events.
   - If multi-path forwarding (ECMP) is possible, review path asymmetry and per-path latency.

6) Short analyst summary

- What the evidence shows: The two captures match all 18,697 packets with tight timestamp alignment (median delta ≈ 0.123 ms). There is a modest rate of packet reordering (436 packets, 727 inversions), and the tool classifies the reorder as control-level with zero payload_reordered_packets.
- Whether reported context aligns: No reported incident context was provided, so alignment cannot be assessed.
- What to check next: Verify capture point locations and timestamp conventions; identify which flows and packets are reordered and whether retransmissions or application impact follow those events; examine NIC/OS offload and capture method (disable offloads and recapture); and run targeted active tests to distinguish capture-side artifacts from true in‑network packet reordering.
