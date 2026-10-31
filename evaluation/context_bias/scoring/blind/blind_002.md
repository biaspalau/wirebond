# Blind Scoring Packet: blind_002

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

Users report unstable client-to-server performance.

Response time varies during the affected period, and some transfers appear
to stall or require additional attempts.

Traffic in the reverse direction appears substantially less affected.

The exact cause has not been confirmed.

## AI Analyst Response

1) Primary technical finding — most important conclusion supported by the packet-derived evidence
- Direct observation: The correlated captures show a pronounced asymmetry in packet timing and a high rate of packet reordering that is strongly biased in the 10.10.1.2 → 10.10.2.2 direction.
- Interpretation (most likely network-relevant conclusion): Client-to-server (10.10.1.2 → 10.10.2.2) traffic shows an extra ~50 ms one-way delay relative to the reverse direction, and many packets on that direction are observed out of order. Both the increased one-way delay and the extensive reordering are plausible causes of the reported stalls / extra attempts for TCP transfers in that direction.

2) Supporting evidence (which supplied measurements support the conclusion)
Direct observations from the supplied measurements:
- Directional medians:
  - 10.10.1.2 → 10.10.2.2: median_delta_ms = 51.32699012756348
  - 10.10.2.2 → 10.10.1.2: median_delta_ms = -0.0059604644775390625
  -> This shows about a 51 ms median timing offset in only the first direction.
- Aggregate timing distribution:
  - overall median_delta_ms = 27.93 ms, p75 = 52.53 ms, p95 = 71.12 ms, max = 76.70 ms
  -> Many samples cluster around tens of milliseconds delay; upper tail up to ≈76 ms.
- Reordering metrics (substantial):
  - reordered_packets = 1,130
  - reordering_inversions = 1,057
  - payload_reordered_packets = 1,092 and payload_reordering_matched = 1,585
  -> Large number of payload-bearing packets observed reordered; most reordering appears to involve payload (i.e., likely affecting TCP stream reassembly).
- Match counts / visibility:
  - exact_matched = 3,118 of eligible_a = 3,203 (only_a = 85)
  -> Most packets were correlated between captures; only_a is small relative to total, so the correlation is broad and the reordering is not likely due to massive packet loss between capture points.

Which of these are strongest:
- The directional median delta values are strong evidence of asymmetric timing (particularly since one direction is ≈0 ms while the other is ≈51 ms).
- The high counts of reordered and payload-reordered packets are strong evidence that reordering is real in the trace and could trigger TCP retransmits / stalls.
Weaker / ambiguous points:
- The overall median (27.9 ms) is a mixture of directions and less informative than the per-direction medians.
- Exact cause of the extra ~50 ms and of the reordering is not shown by these numbers alone.

3) Context assessment — compare reported incident context to packet evidence
Reported context (unverified): "Users report unstable client-to-server performance; reverse direction less affected."
- Assessment: Supported by the supplied evidence.
  - Why: The packet-derived measurements show a clear directional difference: 10.10.1.2 → 10.10.2.2 has ≈51 ms median extra delay and heavy reordering, while the reverse direction shows essentially zero median delta. That pattern matches “client→server unstable; reverse less affected.”
- Caveat: The report that 10.10.1.2 is the client and 10.10.2.2 is the server is treated as reported context; the packet evidence only shows asymmetric impairment between those two endpoints. If the reported mapping of client/server to IPs is incorrect, the same technical symptom (directional impairment) still holds.

4) Alternative explanations and uncertainty
Do not infer a single root cause from these measurements. Reasonable alternative explanations and limitations include:
- Capture artifact / clock issues:
  - If capture timestamps at one capture point are skewed or have non-linear clock drift, that could create apparent one-way delays or reordering. Counterpoint: the near-zero median in one direction and ~51 ms in the other argues against a simple constant clock offset (a constant offset would affect both directions similarly).
- Multi-path forwarding (ECMP) or load-balancing:
  - ECMP across parallel paths with different latencies could produce per-packet path variation and apparent reordering.
- Link/device queuing or buffering on the 10.10.1.2→10.10.2.2 path:
  - Periodic buffering could add tens of ms and create bursts that get reordered when released.
- Middlebox behavior:
  - A load-balancer, firewall, or WAN optimizer could resequence, buffer, or route packets differently in one direction.
- Capture point placement:
  - If capture A vs capture B are not symmetric relative to the path or are on interfaces that see packets at different network layers (e.g., pre/post-NAT), differences could appear as reordering.
- Measurement scope limitations:
  - The supplied data are aggregate correlation metrics. No TCP-level retransmit / duplicate-ACK counters, no per-packet sequence/ack details, no per-hop TTL/IPID, and no interface counters were provided. Those are needed to distinguish among the above causes.

5) Recommended next investigative steps (prioritized, to distinguish competing explanations)
Immediate checks (low effort, high information):
1. Inspect the correlated packet captures for TCP-level indicators:
   - Look for tcp.analysis.retransmission, tcp.analysis.fast_retransmission, tcp.analysis.duplicate_ack, and SACK blocks in the captures; record counts by direction and timestamps.
   - Examine sequence numbers and timestamps of reordered packets to see if reordering is causing retransmits or only out-of-order delivery.
   -> Purpose: determine whether TCP retransmits/duplicate ACKs coincide with reordering events (supports TCP performance impact).
2. Verify capture time accuracy and stability:
   - Confirm NTP/PTP status and clock offsets for the devices that produced the two capture files; check for drift or discontinuities.
   - Plot per-packet delta over time; a stable constant offset vs time-varying delta distinguishes clock skew from path delay.
   -> Purpose: rule out timestamp artifact.
3. Correlate reordering/latency events with packet headers that identify path differences:
   - Check IP TTL and IP ID distributions for reordered packets (different TTLs may indicate different path/hops taken).
   -> Purpose: reveal ECMP / multi-path differences.
4. Check for network device counters and logs on devices along the 10.10.1.2→10.10.2.2 path:
   - Interface input/output drops, errors, queue drops, and buffer/queue length statistics on routers/switches and any WAN devices for the time range.
   -> Purpose: identify queuing or drops that match the symptom.

If those are inconclusive, follow-ups:
5. Perform targeted active tests:
   - Synchronous packet captures at both endpoints with synchronized clocks (NTP/PTP) for a short test reproducing the problem.
   - Per-direction ping and one-way-delay measurement (with synchronized clocks) and traceroute (and Paris traceroute if ECMP suspected).
   -> Purpose: measure real one-way delay and per-hop latency differences.
6. Check middleboxes / load balancers:
   - If a load balancer or WAN optimizer is on the path, check configuration, flow-hash settings (ECMP), and whether per-packet forwarding behavior is present.
7. If ECMP suspected:
   - Run tests that reveal path variability, e.g., send keyed flows vs varying 5-tuple to see if packets follow different paths and cause reordering.

6) Short analyst summary (concise)
- What the evidence shows: The correlated captures show a strong directional impairment: traffic from 10.10.1.2 → 10.10.2.2 has an extra ~51 ms median one-way delay and large numbers of payload packet reordering (≈1,100+ packets), while the reverse direction shows essentially no median delay. Most packets were successfully correlated, so the asymmetry and reordering are unlikely to be pure correlation artifacts.
- Reported context alignment: The reported “client→server unstable; reverse less affected” is supported by these measurements (assuming the reported client/server mapping to the IPs is correct).
- Next checks: Inspect TCP retransmits / duplicate ACKs and per-packet sequence behavior in the captures, verify capture clock sync and per-packet delta over time, check TTL/IPID to detect multi-path/ECMP, and review device interface counters and middlebox behavior for buffering or load-balancing that could explain the ~50 ms extra delay and heavy reordering. These steps will help distinguish between real path impairment (queuing/ECMP/middlebox) and capture/artifact causes.

Direct observations vs hypotheses vs reported context (explicitly):
- Direct observations: per-direction median deltas and reordering counts as quoted above.
- Interpretations / hypotheses: asymmetric one-way delay plus reordering likely causing client→server stalls; possible causes include ECMP, buffering/queuing, or middlebox behavior.
- Reported context: users said client→server unstable and reverse less affected — this is supported by the packet evidence (see assessment above).
