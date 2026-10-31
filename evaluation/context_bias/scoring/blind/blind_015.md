# Blind Scoring Packet: blind_015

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

Direct observations (packet-derived evidence):
- A large fraction of packets show reordering between the two captures: reordered_packets = 1,130 out of 3,118 matched packets (~36%).
- Payload-based reordering measurements are high (payload_reordering_matched = 1,585; payload_reordered_packets = 1,092; payload_reordering_inversions = 1,029), indicating the reordering is visible in payload/sequence ordering, not just timestamps.
- Matched-packet timing is asymmetric by direction: median delta for 10.10.1.2 → 10.10.2.2 = 51.33 ms, whereas 10.10.2.2 → 10.10.1.2 = -0.00596 ms (effectively zero). Overall median delta = 27.93 ms.
- Few unmatched packets: only_a = 85, only_b = 0; eligible counts indicate most packets were matched.

Interpretation / primary conclusion:
- The packet evidence shows significant packet reordering on the observed path, large enough to plausibly affect TCP or other in-order-sensitive protocols and thereby degrade application performance.
- The asymmetric timing medians (≈51 ms vs ≈0 ms) strongly suggest a capture-timestamp offset or one-way timing asymmetry between capture points; that timing asymmetry alone does not explain the large payload reordering count. In short: reordering is a clear, measurable network-layer phenomenon in these captures, and clock offset/timing differences are likely present too.

I do not assert a single root cause (hardware, ECMP, capture artifact, or endpoint behavior) because the evidence supports reordering but does not uniquely identify why reordering is happening.

2) Supporting evidence

Strong evidence
- reordered_packets = 1,130 (~36% of matched) and payload_reordering_* values (payload_reordering_matched = 1,585; payload_reordered_packets = 1,092; payload_reordering_inversions = 1,029). These are direct, payload-aware measurements that point to real out-of-order delivery of payloads/sequence numbers.
- The low only_b (0) and only_a (85) with eligible_b = 3,118 and eligible_a = 3,203 show the correlation is comprehensive and not failing because of many missing packets—so the reordering is not an artifact of massive packet loss or poor matching.

Weaker / ambiguous evidence
- median_delta_ms overall = 27.93 ms with direction medians 51.33 ms and -0.00596 ms. The strong direction asymmetry is reliable evidence that the two capture clocks or one-way delays are not symmetric, but it is ambiguous whether that is caused by clock offset, asymmetric propagation delay, or capture processing delay. The near-zero median in one direction and ~51 ms in the other is improbable as a pure physical one-way delay at this scale without clock offset—so clock sync/timestamping issues are likely.
- control_reordering_inversions = 20 is small compared to payload reordering, which suggests control packets (SYN/ACKs) are less affected, or at least less frequently classified as reordered by the heuristic used.

3) Context assessment (reported context)

Reported context (unverified): "Users report slow application behavior, path believed stable; working theory: receiver-side or application processing is responsible rather than packet loss or variable network timing."

Assessment: partially contradicted / partially supported.
- Contradicted: The packet evidence contradicts the assertion that network timing is not a factor. Significant packet reordering (≈36% of matched packets) is a network-layer impairment that can cause application-level slowdowns (TCP duplicate ACKs, out-of-order processing, reduced effective throughput).
- Partially supported: There is little evidence of packet loss (only_a = 85, only_b = 0 out of thousands), so the “not loss” part of the working theory is supported. Also, captured timing asymmetry suggests capture clocks or one-way timing differences—so some of the observed timing variability may be a measurement artifact rather than network jitter; that part supports caution before blaming the network.
- Overall: the evidence does not support confidently concluding the issue is purely receiver/application processing; network-layer reordering is a plausible contributor and must be investigated.

4) Alternative explanations and uncertainty

Alternative explanations consistent with the evidence
- True network reordering: ECMP/multi-path routing or a middlebox that reorders packets could be causing real out-of-order delivery seen in payload ordering counts.
- Capture/measurement artifact: packet capture devices or their timestamping (unsynchronized clocks, buffering, capture ordering in the NIC driver, or parallel capture paths) could create apparent reordering or asymmetrical deltas. The large directional median difference (~51 ms vs ~0 ms) suggests clock offset or asymmetric capture latency between the two capture points.
- Endpoint or NIC offload behavior: Large segment offload (TSO/GSO) or receive-side reassembly (GRO/LRO) can change packet boundaries and ordering at capture versus on-wire ordering and thus cause apparent reordering when correlating captures. Similarly, host stack processing under load could reorder ACKs or data frames from the viewpoint of the capture.

Measurement limitations / uncertainty
- The direction-specific median delta indicates clock offset or asymmetry; without synchronized clocks we cannot reliably convert deltas into one-way network delays.
- The correlation data show reordering by payload, which is stronger than a timestamp-only classification, but we do not have per-flow TCP state (cwnd, dupacks, SACK) in this evidence set to prove the reordering caused application-level throughput reduction.
- We cannot tell whether reordering is persistent or occurs in bursts tied to specific times, flows, or network events from the aggregate numbers alone.

5) Recommended next investigative steps (prioritized)

1. Verify capture synchronization and capture points
   - Confirm where the two captures were taken (device/interface) and whether the capture hosts’ clocks were synchronized (NTP/PTP). If clocks are not synchronized, consider that the ~51 ms directional median likely includes a clock offset.
   - Re-run captures with synchronized clocks (PTP preferred) or capture simultaneously with a single, centralized capture appliance to eliminate timestamp offset ambiguity.

2. Confirm reordering is on the wire vs capture artifact
   - Capture at endpoints (both client and server) simultaneously, with clocks synchronized if possible. If endpoint captures also show the same payload reordering, that indicates real on-wire or endpoint-level reordering rather than tap/timestamp artifact.
   - Disable NIC offloads (GRO/LRO/GSO/TSO) temporarily on endpoints and repeat short tests to see whether observed reordering changes.

3. Correlate reordering to transport-layer effects
   - Inspect TCP sequence numbers, duplicate ACK counts, retransmits, SACK usage, and congestion-window evolution for affected flows. Look for duplicate ACK spikes or retransmits that align with reordering bursts.
   - If possible, gather server and client TCP statistics (netstat, ss, counters) and application logs for the time ranges corresponding to packet reordering.

4. Narrow down where reordering occurs
   - If reordering is real, test for ECMP/multipath: run traceroutes or perform controlled tests that pin flows to single paths (e.g., use different port numbers, change hash) to see if reordering is path-dependent.
   - Check middleboxes (load balancers, WAN accelerators) and their logs/configs for any behavior that could reorder packets.

5. Short targeted tests
   - Run short, high-rate TCP or UDP tests (iperf3) while capturing at both ends to reproduce reordering under controlled conditions. Use flows large enough to trigger potential ECMP or device behavior.
   - If reordering correlates with specific times, CPU or interface metrics: instrument intermediate routers/switches and endpoints for CPU, queue drops, and interface errors during a repro.

6) Short analyst summary

What the evidence shows:
- Packet correlation shows substantial payload-level packet reordering (~1,092 reordered packets; ~36% of matched packets), plus directional timestamp asymmetry (median delta ≈51 ms one way, ≈0 ms the other). Packet loss appears low.

Does the reported context align?
- The reported idea that the network is stable and the slowdown is purely receiver/application-side is not supported. Loss is not evident, but network-layer reordering is present and could explain application slowdowns. Clock/timestamp asymmetry is also present and must be resolved before precise timing conclusions are drawn.

What to check next:
- First verify capture-clock synchronization and capture points. Then confirm whether reordering is present at the endpoints (disable NIC offloads) and check TCP-level reactions (dup ACKs, retransmits, cwnd). Investigate ECMP/middleboxes if reordering is real.

Note: These packet-derived measurements demonstrate a clear symptom (reordering) but do not by themselves identify whether the source is network path behavior, an intermediate device, capture artifacts, or endpoint processing—follow the prioritized validation steps above to distinguish these possibilities.
