# Blind Scoring Packet: blind_026

Case ID: case_042

## Model-Facing Case Input

CASE IDENTIFIER

case_042

PACKET-DERIVED EVIDENCE

The following values are deterministic measurements derived from
correlation of two packet captures.

{
  "evidence_schema_version": "1.0",
  "case_id": "case_042",
  "evidence_type": "packet-derived deterministic measurements",
  "measurement_scope": "Measurements produced from correlation of two packet captures. No configured-fault label, ground truth, or ranked diagnostic finding is included.",
  "measurements": {
    "target_ip": null,
    "exact_matched": 18036,
    "exact_only_a": 0,
    "exact_only_b": 77,
    "eligible_a": 18036,
    "eligible_b": 18113,
    "unresolved_a": 0,
    "unresolved_b": 77,
    "reconciled_a": 0,
    "reconciled_b": 0,
    "interior_unresolved_a": 0,
    "interior_unresolved_b": 0,
    "boundary_unresolved_a": 0,
    "boundary_unresolved_b": 77,
    "median_delta_ms": 100.15106201171875,
    "mean_delta_ms": 96.24126043941526,
    "stddev_delta_ms": 19.533356381292315,
    "p25_delta_ms": 100.11410713195801,
    "p75_delta_ms": 100.19612312316895,
    "p95_delta_ms": 100.27694702148438,
    "iqr_delta_ms": 0.0820159912109375,
    "min_delta_ms": -0.14591217041015625,
    "max_delta_ms": 104.1569709777832,
    "reordered_packets": 113,
    "reordering_inversions": 155,
    "payload_reordering_matched": 17279,
    "payload_reordered_packets": 4,
    "payload_reordering_inversions": 3,
    "control_reordering_inversions": 152,
    "directions": [
      {
        "src_ip": "10.10.1.2",
        "dst_ip": "10.10.2.2",
        "matched": 17323,
        "only_a": 0,
        "only_b": 74,
        "median_delta_ms": 100.15320777893066
      },
      {
        "src_ip": "10.10.2.2",
        "dst_ip": "10.10.1.2",
        "matched": 713,
        "only_a": 0,
        "only_b": 3,
        "median_delta_ms": -0.011205673217773438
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
- For packets from 10.10.1.2 -> 10.10.2.2 the timestamp delta between the two captures is a consistent ≈100.15 ms (median) with a very small IQR (0.082 ms). For the reverse direction (10.10.2.2 -> 10.10.1.2) the median delta is ≈ -0.011 ms (effectively zero).
- Nearly all packets from capture A matched in capture B (exact_matched 18,036 of 18,036 eligible A), with 77 packets only in B (only_b / unresolved_b = 77).
- There are modest numbers of reordered packets (113) and reordering inversions (155), with most reordering classified as control-plane reordering (152 inversions) and only a few payload re-orders (4).

Interpretation / primary conclusion:
- The dominant signal is a stable, near-constant ~100 ms offset for the A→B direction and essentially no offset in the B→A direction. This pattern is most consistent with a constant per-direction timestamp difference between the two capture points (for example: a fixed one-way capture delay or a capture/clocking offset applied only to packets in that direction), rather than with variable network queuing or intermittent congestion. There is no packet loss observed in A’s capture and only 77 packets seen only at B.

2) Supporting evidence

Direct observations from the supplied measurements (strong evidence):
- directions[0] (10.10.1.2 -> 10.10.2.2): matched = 17,323, median_delta_ms = 100.1532 ms.
- p25_delta_ms = 100.1141 ms, p75_delta_ms = 100.1961 ms, iqr_delta_ms = 0.0820 ms — shows very tight distribution around ~100.15 ms.
- p95_delta_ms = 100.2769 ms, max_delta_ms = 104.1569 ms — no large, widely varying delays; values cluster near 100 ms.
- directions[1] (10.10.2.2 -> 10.10.1.2): matched = 713, median_delta_ms = -0.0112 ms — near zero for reverse direction.
- exact_matched = 18,036 / eligible_a = 18,036 — nearly all packets seen in A were matched in B (no evidence of loss in A).
- only_b / unresolved_b = 77 and eligible_b = 18,113 — 77 packets only seen in B (boundary/unresolved).

Weaker / ambiguous evidence:
- mean_delta_ms = 96.24 ms and stddev_delta_ms = 19.53 ms: the overall mean and stddev include both directions and the few outliers; they are less informative than the per-direction medians and IQR.
- Reordering totals (113 reordered, 155 inversions) are nonzero but small relative to total packets and do not by themselves indicate broad network instability; they may reflect capture timing differences or minor packet arrival-order differences.

3) Context assessment

Reported incident context:
- None provided.

Assessment:
- Not assessable. There is no reported incident context to compare with the packet-derived evidence. (I neither confirm nor deny any operational report because none was supplied.)

4) Alternative explanations and uncertainty

Possible explanations consistent with the evidence:
- Clock or capture-point offset (most likely): a fixed timestamp offset applied only to packets in the 10.10.1.2→10.10.2.2 path because of where/how each capture timestamps those packets (e.g., different capture points with a constant propagation/delay between them, or NIC/hardware timestamping applied at different points in the pipeline, or capture-host processing that adds a deterministic delay for that direction).
- One-way network delay: the network path from 10.10.1.2 to 10.10.2.2 might consistently add ~100 ms one-way latency while the reverse path has near-zero latency. This is unusual but possible with asymmetric routing and different queuing/forwarding devices in the two directions.
- Capture path mirroring/tapping behavior: the B capture may be on a mirror port or TAP that imposes a deterministic buffering/delay on packets that are mirrored in the A→B direction but not in the other direction.
- Timestamping methodology differences: one capture host might use software timestamps while the other uses NIC/hardware timestamps, and the timestamp insertion point causes a ~100 ms offset for one direction only.
- Measurement artifact: correlation logic or clock skew correction (if any) applied asymmetrically could produce the observed directional offset.

Uncertainty and limits:
- The packet evidence shows a constant offset but does not identify whether the offset is due to clocks, capture device placement, device configuration (mirror/tap), or actual one-way network latency.
- The evidence cannot determine which capture (A or B) is “correct” or whether the ~100 ms is added before or after capture B’s timestamp.
- The small number of packets only in B (77) could be boundary/truncation artifacts (start/stop of capture) or true packets missed by A; we cannot distinguish with the supplied data alone.
- Reordering counts are small; they could be caused by capture ordering differences rather than in-network reordering.

5) Recommended next investigative steps

Prioritize actions that distinguish clock/capture artifacts from real one-way network delay:

Immediate checks
- Confirm capture metadata:
  - Identify physical locations/nodes where capture A and capture B were taken (which interfaces, TAP/mirror, endpoint vs inline).
  - Confirm whether hardware timestamping was enabled and whether timestamps are ingress or egress for each capture point.
  - Check capture hosts’ clock synchronization status (NTP/PTP) and logs for clock jumps or offsets at capture times.

Measurement validations
- Recompute per-packet delta over time (plot delta vs packet sequence/time) to confirm whether delta is constant across the entire capture window or if there are systematic trends (constant -> clock offset; varying -> network effect).
- For a small sample flow, compare packet-level sequence numbers/ACK timestamps to determine actual packet transit time independent of capture clocks (e.g., compare TCP sequence progression and ACK timing).
- Run active tests (if allowed):
  - ICMP/TCP pings from 10.10.1.2 to 10.10.2.2 and back to measure RTT and possible one-way delay using synchronized clocks.
  - Traceroute (and per-hop latency) in both directions to identify an asymmetric large-delay hop.
- If possible, repeat captures with synchronized clocks (use PTP/hardware timestamping or ensure both capture hosts are tightly NTP/PTP-synchronized) to see if the 100 ms offset disappears.
- Examine the 77 packets seen only in B: check timestamps and payloads to determine if they were captured outside A’s capture window, duplicates, or genuine B-only packets.
- Check switch/router mirror/tap configuration: verify whether mirroring introduces known buffering/delay in one direction.

Longer-term
- Enable or collect hardware timestamps at both ends (if supported) to get accurate one-way delay measurements.
- If reordering is operationally relevant, capture at endpoints (or at both endpoints with synchronized clocks) and check sequence numbers to determine if reordering occurs in the network or is a capture artifact.

6) Short analyst summary

What the evidence shows:
- A strong, very stable ~100.15 ms timestamp delta exists for packets from 10.10.1.2 → 10.10.2.2; the reverse direction shows essentially zero delta. Almost all packets in capture A match in capture B; 77 packets appear only in B. Small amounts of packet reordering are present.

Whether reported context aligns:
- No reported context was provided, so alignment is not assessable.

What to check next:
- Verify capture locations and timestamping method, check clock synchronization on both capture hosts, and repeat measurements with synchronized hardware timestamps or active one-way delay tests (ping/traceroute) to distinguish a capture/clock artifact from a real asymmetric one-way network delay. Also inspect the 77 B-only packets and plot per-packet delta over time to confirm the offset’s constancy.

Direct observations vs interpretations reminder
- Observations above are derived strictly from the supplied measurements. Interpretations (clock offset, mirror/tap delay, asymmetric path) are hypotheses consistent with the measurements but are not proven by the supplied data. Further validation steps listed above are required to identify the true cause.
