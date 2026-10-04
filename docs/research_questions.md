# WireBond Research Questions

## Project Framing

Packet-capture analysis is not performed without tooling. Existing tools such as
Wireshark and TShark provide extensive packet decoding, protocol analysis,
filtering, statistics, TCP analysis indicators, conversations, flow views, and
other analyst-assistance features.

WireBond therefore does not claim that packet analysis currently lacks
automation or decision support.

The narrower research problem is that investigations involving multiple
capture points still require analysts to correlate packet observations across
files, account for capture artifacts and packet transformations, combine
multiple indicators, and convert packet-level evidence into defensible
diagnostic hypotheses.

WireBond investigates whether deterministic cross-capture evidence
correlation, combined with an evidence-grounded explanation layer, can reduce
analyst effort while preserving technical traceability.

## Primary Research Question

Can deterministic cross-capture correlation reduce analyst investigation time
while maintaining diagnostic accuracy compared with a standard
Wireshark/TShark-based workflow?

## Secondary Research Question

Does an AI explanation layer grounded in structured WireBond evidence produce
more traceable, consistent, and useful investigative guidance than an AI
approach provided with less-structured packet-analysis output?

## Tertiary Research Question

Which combinations of packet-level evidence are sufficient to rank likely
network fault hypotheses without overstating root cause?

## Current Core Scope

WireBond currently prioritizes:

1. latency and timing anomalies;
2. packet disappearance/loss and retransmission behavior;
3. packet duplication;
4. packet reordering;
5. dual-capture TCP correlation;
6. segmentation/offload-aware TCP reconciliation.

## Secondary / Stretch Scope

The following are secondary or stretch goals:

- TCP connection-health analysis;
- TCP flow-control analysis;
- MTU and fragmentation analysis.

## Future Work

The following are outside the current primary evaluation scope:

- BGP/MPLS control-plane diagnosis;
- general IDS functionality;
- broad DDoS detection;
- general beaconing detection;
- malware identification;
- Wireshark plugin integration.

## AI Role

The current architecture places AI after deterministic analysis:

PCAP
→ TShark
→ deterministic WireBond analysis
→ Evidence
→ Findings
→ AI explanation

This architecture is a research hypothesis, not an assumed conclusion.

WireBond will experimentally compare:

- a less-structured AI condition using packet-analysis/TShark-derived context;
- an evidence-grounded AI condition using structured WireBond findings.

The comparison will evaluate correctness, evidence traceability, unsupported
claims, consistency, and usefulness of recommended investigative steps.
