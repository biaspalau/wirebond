# Blind Scoring Packet: blind_009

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

Direct observation:
- The two captures correlate very well: all 18,697 eligible packets were exactly matched (exact_matched = 18697, eligible_a = eligible_b = 18697, unresolved_a/b = 0).
- Inter-capture timing offset is small and consistent (median_delta_ms = 0.123 ms, mean = 0.118 ms, stddev = 0.062 ms, p25 = 0.101 ms, p75 = 0.153 ms).
- Some packet reordering/inversions were detected (reordered_packets = 436, reordering_inversions = 727), and these were classified as control-plane reordering (control_reordering_inversions = 727) with payload-level reordering not observed (payload_reordered_packets = 0, payload_reordering_inversions = 0).

Interpretation (most important conclusion supported by the evidence):
- The captures are well-correlated with a small, stable timing offset/jitter between capture points. The measured packet reordering appears to be limited to control-level ordering differences between the captures (likely capture/measurement ordering/timestamping differences) rather than genuine payload reordering on the wire. There is no strong evidence of large latency, high jitter, or payload corruption in the observed traffic.

2) Supporting evidence

Direct observations from the supplied measurements (strong evidence):
- exact_matched = 18697 and eligible_a/b = 18697 with unresolved counts = 0: high confidence that packet matching between captures is complete and reliable.
- median_delta_ms = 0.123 ms, mean_delta_ms = 0.1176 ms, stddev_delta_ms = 0.0621 ms, p25/p75 close together: supports a small, consistent inter-capture time offset with low jitter.
- payload_reordered_packets = 0 and payload_reordering_inversions = 0: no payload-level reordering detected in the correlated flows.

Evidence indicating reordering but with ambiguity (weaker/ambiguous):
- reordered_packets = 436 and reordering_inversions = 727 with control_reordering_inversions = 727: indicates packet order differences detected by the correlation algorithm, but since payload-level reordering is zero, these are likely control/timestamp/order artifacts. This is suggestive, not definitive, that reordering is a capture/timestamp phenomenon rather than network reordering.

Directional observations:
- Direction counts are heavily asymmetric: 10.10.1.2 -> 10.10.2.2 matched = 17,361 while 10.10.2.2 -> 10.10.1.2 matched = 1,336. Per-direction median deltas differ slightly (A->B median = 0.126 ms; B->A median = -0.0188 ms), indicating a small direction-dependent offset between the two capture clocks or processing delays.

3) Context assessment

Reported incident context:
- No incident context was provided.

Assessment:
- Not assessable. Because no operational description or user-reported symptoms were supplied, we cannot evaluate whether the packet evidence supports, partially supports, or contradicts any claimed incident. All conclusions below are drawn solely from the packet-derived measurements.

4) Alternative explanations and uncertainty

Possible interpretations consistent with the measurements:
- Capture/timestamp artifacts: The control-level reordering could be caused by differences in packet timestamping, capture buffering, NIC/driver behavior, or the capture tool queueing (e.g., one capture re-orders frames slightly when passing to user-space), producing control reordering inversions while payload order remains intact.
- Measurement correlation artifact: The correlation algorithm might create control reorder counts when mapping packets across capture buffers that handled bursts differently.
- Genuine network reordering but limited to headers: Unlikely given payload_reordered_packets = 0, but if only very small fragments or meta-fields are affected, it might not register as payload reordering under the algorithm’s criteria.
- Asymmetric capture path delays: The small direction-dependent median delta could reflect different capture node processing delays or unsynchronized clocks.

Limitations / uncertainties:
- The measurements do not include packet timestamps for individual reorder events or transport-level sequence numbers, so we cannot definitively determine whether the reordering was caused at the network level or at the capture/host level.
- We do not have information about clock synchronization between capture points (NTP/PTP/hardware timestamping), NIC offloads, or capture hardware/software versions — all of which affect interpretation.
- No application- or user-level symptoms were supplied to correlate with the observed control reordering.

5) Recommended next investigative steps (prioritized)

1. Inspect transport headers around reordered packets:
   - Extract a short window of packets containing several of the detected reordering events (both capture points) and inspect TCP/UDP sequence numbers, ACKs, and payload ordering to confirm whether payload/sequence order changed on the wire or only in timestamps/order seen by captures.
2. Compare timestamps at packet-granularity:
   - Produce a timeline of timestamps (both capture points) for a handful of reordering inversions to see if one capture consistently timestamps packets in an order different than the other (indicative of capture-side reordering).
3. Check capture environment and clock sync:
   - Verify clock synchronization method and accuracy between capture hosts (NTP/PTP/hardware). If clocks are unsynchronized or drifting, enable or use hardware timestamps or PTP to reduce ambiguity.
4. Disable NIC offloads and re-run:
   - If captures were taken on end-hosts, repeat captures with TCP/UDP checksum and segmentation offloads disabled to avoid kernel/NIC reassembly effects that can change order/timing of packets handed to libpcap.
5. Use an inline tap or mirrored switch port:
   - Capture using a network tap or switch SPAN/ERSPAN (if already used, verify configuration) to see if reordering persists when using a different capture method.
6. Correlate with TCP indications of reordering/loss:
   - Search for retransmissions, duplicate ACKs, out-of-order TCP flags in the captures. Presence of retransmits/dup-acks would support network-level reordering; absence supports capture-side artifact.
7. Collect additional samples:
   - If possible, reproduce and capture multiple runs to see whether control reordering count is stable or intermittent.

6) Short analyst summary

What the evidence shows:
- The two captures match every eligible packet with a small, stable inter-capture timing offset (median ~0.123 ms, low jitter). The correlation detected 436 reordered packets and 727 reordering inversions, but these are flagged as control-level only with no payload reordering detected.

Context alignment:
- No reported incident context was provided, so alignment cannot be assessed.

What to check next:
- Inspect packet-level sequence numbers and per-packet timestamps for the detected reordering events, verify capture host clock synchronization and NIC offload settings, and (if needed) reproduce captures using hardware timestamps or a network tap to determine whether the reordering is a capture artifact or a genuine network condition.
