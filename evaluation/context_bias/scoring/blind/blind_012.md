# Blind Scoring Packet: blind_012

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

1) Primary technical finding

Direct observation:
- The packet-correlation metrics show a strong, directionally asymmetric impairment on traffic from 10.10.1.2 → 10.10.2.2: a large number of packets are reordered (1130 total reordered; 1057 reordering inversions), and the direction 10.10.1.2→10.10.2.2 has a median delta ≈ 51.3 ms while the reverse direction has a median delta ≈ −0.006 ms.

Primary conclusion (interpreted from the evidence):
- There is substantial packet reordering and much greater per-packet timing dispersion for traffic sourced at 10.10.1.2 toward 10.10.2.2. The reverse direction shows little timing shift and far fewer unmatched packets. This asymmetric reordering/latency is the most important finding supported by the packet-derived measurements.

2) Supporting evidence

Strong evidence
- Reordered packets: 1130 total reordered, with 1057 reordering inversions (large absolute count = systematic reordering).
- Payload-level reordering: payload_reordering_matched 1585, payload_reordered_packets 1092, payload_reordering_inversions 1029 (reordering involves payload data, not only control packets).
- Directional asymmetry in timing: direction 10.10.1.2→10.10.2.2 median_delta_ms ≈ 51.33 ms (substantial positive shift); direction 10.10.2.2→10.10.1.2 median_delta_ms ≈ −0.006 ms (near zero).
- Matched/only counts: exact_matched 3118, exact_only_a 85, exact_only_b 0 (capture A observed some packets not seen in B; no unmatched only in B).

Weaker / ambiguous evidence
- Overall median_delta_ms ≈ 27.93 ms and wide spread (stddev ≈ 27.52 ms, p75 ≈ 52.5 ms) show large timing variance overall but hide the directional split; direction-specific medians give the clearer picture.
- min_delta_ms and small negative percentiles (p25 ≈ −0.005 ms, min ≈ −0.358 ms) show some packets are observed slightly earlier in the other capture—these small negative values are near measurement resolution and are ambiguous as clock/sync artifacts.

3) Context assessment (reported incident context)

Reported context (unverified): users report unstable client→server performance and stalls; reverse direction less affected.

Assessment vs packet evidence:
- Supported. The packet-derived evidence shows directional impairment (10.10.1.2→10.10.2.2) with substantial reordering and timing variability, while the reverse path shows negligible timing shift. This is consistent with reported unstable transfers in one direction and the reverse being less affected.

Notes:
- The packet evidence does not by itself identify which host is the “client” or “server”; the reported mapping of client/server should be validated independently before making operational changes.

4) Alternative explanations and uncertainty

Direct observations do not prove root cause. Reasonable alternative explanations and measurement limitations:

Possible network causes
- Asymmetric forwarding with per-packet load-balancing or ECMP across parallel paths that have different delays, causing out-of-order arrival and timing dispersion.
- A middlebox (e.g., load-balancer, WAN accelerator, link-level aggregation device) reordering or buffering packets in that direction.
- Link-level issues (flapping link/rate-limiting or queuing/buffering on a hop in that direction) that cause batches to be delayed and arrive out of order.

Measurement/collection artifacts
- Capture clock skew or offset between the two packet captures can distort deltas. However:
  - A simple constant clock offset would shift deltas similarly for both directions; the pronounced asymmetry (≈51 ms vs ≈0 ms) makes a pure constant offset less likely to explain the directional reordering count.
  - Clock skew could complicate quantification of the absolute delays but is unlikely to produce payload reordering inversions by itself.
- Packet loss at one capture point (exact_only_a = 85) or packet truncation could inflate reordering metrics or reconciliation counts.
- Host-level effects (NIC offloads, TCP segmentation offload, virtualization scheduling) might alter packetization/timestamps seen at capture points.

Uncertainty summary
- The evidence is strong that packets are being delivered out-of-order and with variable delay in one direction, but it cannot uniquely attribute the cause (ECMP, middlebox, link issue, or capture artifact). Additional validation is required.

5) Recommended next investigative steps (prioritized)

Validate measurement integrity
- Confirm capture locations and roles (which capture is “A” vs “B”, and where in the path each capture was taken).
- Check clock synchronization (NTP offsets) on the capturing hosts. If not synchronized to high precision, resynchronize and, if possible, re-run a short capture to see whether deltas persist.

Distinguish path vs capture artifact
- Capture at the endpoints (on 10.10.1.2 and on 10.10.2.2) simultaneously if possible. Endpoint captures remove ambiguity from inline capture loss/duplication and show whether reordering is visible at the hosts.
- If endpoints cannot be captured, add an additional capture point on an intermediate device/router on the suspected forward path to narrow which hop introduces reordering.

Investigate network devices and configuration
- Check routers/switches on the forward path for ECMP/per-flow hashing configuration, interface errors, or flapping links. Collect interface counters (errors, drops, packet/byte counts) for the time window.
- Check load-balancer or WAN optimization device logs/config (if present) for flow redistribution, resequencing, or buffering activity.
- Review any QoS, shaping, or traffic-engineering rules that could differentially affect the 10.10.1.2→10.10.2.2 flows.

TCP-level validation
- On captures or endpoint traces, look for TCP retransmits, out-of-order notifications, duplicate ACKs, and the impact on throughput. Correlate reordering events with retransmits/stalls reported by users.
- If TCP retransmits are observed on the same time windows as the reordering, capture the sequence/ack behavior to quantify user-visible impact.

Short targeted tests
- Run repeated traceroutes and pings from 10.10.1.2 to 10.10.2.2 and vice versa while capturing, to detect per-hop latency differences or asymmetric routing.
- If ECMP suspected: run multiple flows with 5-tuple variations (change port numbers) to see whether some flows are consistently reordered and others are not.

6) Short analyst summary

What the evidence shows
- Packet-correlation metrics show substantial and directional packet reordering and timing dispersion on traffic from 10.10.1.2 → 10.10.2.2 (median delta ≈ 51 ms, ~1,000+ reordering inversions involving payload). The reverse direction shows near-zero median delta and far fewer anomalies.

Does reported context align
- Yes. The user report of unstable client→server transfers and the reverse direction being less affected is consistent with the packet-derived evidence, assuming the reported client/server mapping corresponds to the measured IP direction.

What to check next
- Verify capture clock sync and capture locations, obtain endpoint captures, inspect intermediate devices for ECMP/load-balancing or buffering, and examine TCP retransmits/duplicate ACKs to confirm user-impact and localize the device/hop causing reordering.
