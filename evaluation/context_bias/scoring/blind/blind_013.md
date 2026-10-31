# Blind Scoring Packet: blind_013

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
- Packets from 10.10.1.2 → 10.10.2.2 show a consistent positive timing offset of about +100 ms between the two captures (matched=17,323; median_delta_ms = 100.153 ms).
- Packets in the reverse direction 10.10.2.2 → 10.10.1.2 show essentially no offset (matched=713; median_delta_ms = -0.011 ms).

Interpretation / hypothesis:
- The dominant measurable effect is a stable ~100 ms one-way timing difference between the two capture points for traffic from 10.10.1.2 to 10.10.2.2. This looks like a constant offset (low IQR, tight p25/p75) rather than a highly variable transient delay.
- There is no strong evidence in these measurements of large variable jitter on that path (IQR ≈ 0.082 ms, p95 ≈ 100.277 ms), though the stddev=19.53 ms indicates some spread and max up to ~104 ms.

I do not assert a root cause (clock skew vs real network latency) because the evidence supports a consistent offset but does not by itself prove whether it is due to capture-clock differences or true one-way network delay.

2) Supporting evidence

Direct observations from the supplied measurements:
- Overall median_delta_ms = 100.151 ms; mean_delta_ms = 96.241 ms; stddev_delta_ms = 19.533 ms.
- Directional breakdown:
  - 10.10.1.2 → 10.10.2.2: matched=17,323, median_delta_ms = 100.153 ms.
  - 10.10.2.2 → 10.10.1.2: matched=713, median_delta_ms = -0.011 ms.
- Delta distribution is narrow around the median (p25 ≈ 100.114 ms, p75 ≈ 100.196 ms, IQR ≈ 0.082 ms) with p95 ≈ 100.277 ms.
- min_delta_ms = -0.146 ms, max_delta_ms = 104.157 ms (shows a few values near 104 ms; most cluster around ~100 ms).
- Reordering: reordered_packets = 113, reordering_inversions = 155; payload_reordering_matched = 17,279, payload_reordered_packets = 4 (few payload reorders), control_reordering_inversions = 152 (most reordering associated with control packets).
- unmatched/boundary packets: only_b = 77 (all unmatched packets are in capture B boundary).

Why this supports the finding:
- The large, consistent directional median offset (100 ms) with narrow IQR is the strongest single signal in the data. The asymmetry between directions (≈100 ms vs ≈0 ms) reinforces that this is not a symmetric RTT effect but a directional timing difference between capture points or along one direction of the path.

Weaker/ambiguous observations:
- The stddev (~19.5 ms) and max (~104 ms) show some spread—could reflect small variable queuing, measurement noise, or clock drift; they do not contradict a stable offset but add uncertainty about its origin.
- Reordering counts (113 packets) are moderate; payload-level reordering is rare (4 packets), so reordering likely doesn't explain the large offset.

3) Context assessment

Reported context:
- No incident context was provided.

Assessment:
- Not assessable. There is no external incident report to corroborate or contradict the packet-derived evidence. All conclusions below are based solely on the packet measurements.

4) Alternative explanations and uncertainty

Possible explanations consistent with the evidence:
A. Clock offset between capture devices
   - One capture host’s clock is ~100 ms offset relative to the other (or timestamps are recorded at different points in the packet capture pipeline causing consistent delay).
   - Evidence consistent with this: very stable ~100 ms shift across many packets in one direction, narrow IQR.

B. One-way network path delay (real per‑packet latency)
   - The network path from 10.10.1.2 → 10.10.2.2 actually adds ~100 ms one-way delay (e.g., routing via a link with ~100 ms propagation/queuing).
   - Evidence consistent: consistent per-packet delay around 100 ms. However, for a real network delay we would normally expect at least some impact on the reverse direction or visible RTT inflation; here reverse direction shows ≈0 ms offset, which argues against symmetric path latency but does not exclude asymmetric routing.

C. Capture processing buffering at a capture point
   - One capture point (likely the device that produced the B timestamps) buffers or batches packets (e.g., mirroring/SPAN device with buffering, or capture on a device with introduced processing latency) causing a constant ~100 ms delay for packets in one direction.

D. Measurement/calculation artifact
   - The correlation method or timestamp granularity could introduce a per-direction bias. Given the directional medians differ strongly, a correlation artifact that depends on packet order or direction is possible.

Uncertainty and limits:
- These measurements do not distinguish between true network one-way delay and capture-clock/timestamping offsets.
- The correlation results give direction-specific deltas but do not include absolute clock sync info (NTP/PTP), so clock skew/offset cannot be ruled out.
- The small number of matches in the reverse direction (713 vs 17,323) may bias the precision of the reverse median.

5) Recommended next investigative steps

Prioritize actions that will distinguish clock/timestamp artifacts from real network delay:

1. Verify clock synchronization on both capture hosts:
   - Check NTP/PTP status and drift logs for both capture systems during the capture interval.
   - If unsynchronized, re-run synchronized captures (or gather additional captures with both hosts synced) and correlate again.

2. Inspect raw capture timestamps and a few representative packets:
   - Compare timestamps of SYN and SYN/ACK for the same TCP connection to estimate one-way vs RTT behavior.
   - Plot timestamp difference over time to see whether offset is constant, drifting, or step-changed.

3. Repeat measurement with controlled test traffic:
   - Generate known traffic (e.g., ping, iperf, or a TCP stream) and capture simultaneously on both sides while ensuring clocks are synced; measure one-way latency.
   - If possible, run tests in both directions.

4. Check capture locations and device behavior:
   - Confirm where each capture was taken (host interfaces, switch SPAN port, inline device). Look for mirroring/span buffer settings, packet sampling, or processing that could add fixed latency.
   - If one capture is on a mirror port or a monitoring appliance, review its documentation for known mirroring latency.

5. Investigate the moderate packet reordering and unmatched boundary packets:
   - Examine the unmatched only_b (77) packets to see if they are concentrated at capture start/end (capture boundary) or are specific packet types.
   - Inspect reordered control packets (control_reordering_inversions = 152) to determine if reordering correlates with buffering or capture ordering artifacts.

6. If network latency is suspected, run path diagnostics:
   - Traceroute and per-hop delay measurements from both endpoints to identify any single hop adding ~100 ms in one direction.
   - If asymmetry is found, investigate routing and path differences (asymmetric paths, traffic shaping, or a queued link).

6) Short analyst summary

What the evidence shows:
- A strong, direction-specific ~100 ms timing offset for traffic 10.10.1.2 → 10.10.2.2 (median ≈ 100.15 ms across 17,323 matched packets) while the reverse direction shows ≈0 ms median offset. The offset is stable (narrow IQR) though there is modest spread (stddev ≈ 19.5 ms). A small number of packets are unmatched in capture B (77), and there is moderate packet reordering, mostly involving control packets.

Reported context alignment:
- No incident context was provided, so alignment cannot be assessed.

What to check next:
- Verify clock sync on capture hosts, inspect raw timestamps for drift, and re-run synchronized captures or controlled tests to determine whether this is a capture-timing artifact or a real one-way network delay. Also examine capture locations (SPAN/mirroring) and look for buffering/processing that could insert ~100 ms delay.
