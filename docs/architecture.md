# WireBond Architecture

## 1. Overview

WireBond is an evidence-grounded packet-capture analysis framework for
network and security investigations.

The system is designed to analyze one or two PCAP/PCAPNG files using
TShark as the packet-decoding engine and a deterministic Python analysis
pipeline for:

- packet normalization;
- TCP flow reconstruction;
- cross-capture packet correlation;
- timing analysis;
- packet-loss evidence;
- duplication evidence;
- reordering evidence;
- TCP health indicators;
- segmentation/coalescing reconciliation;
- higher-level ranked findings.

WireBond separates packet evidence from interpretation.

The deterministic engine is responsible for producing packet-level facts,
structured evidence, and ranked findings. WireBond v1.0 does not invoke an
AI model during normal CLI analysis.

The repository also contains a separate experimental AI evaluation pipeline.
That pipeline operates on sanitized packet-derived evidence and treats AI as
a secondary interpretation layer rather than a source of packet truth.

---

## 2. Design Goals

WireBond is designed around the following goals:

1. Produce repeatable analysis from PCAP/PCAPNG files.
2. Preserve packet-level evidence and frame references.
3. Distinguish directly observed facts from inferred conclusions.
4. Support both single-capture and dual-capture workflows.
5. Avoid treating every unmatched packet as proven network loss.
6. Support segmentation changes between capture points.
7. Handle retransmissions and repeated packet fingerprints safely.
8. Analyze timing separately from packet identity.
9. Support multiple simultaneous network impairments.
10. Produce results that can be validated manually in Wireshark/TShark.
11. Keep AI explanation non-authoritative and grounded in deterministic
    WireBond evidence.

---

## 3. High-Level Architecture

```text
                   +----------------------+
                   |   PCAP / PCAPNG A    |
                   +----------+-----------+
                              |
                              v
                    +-------------------+
                    |   TShark Reader   |
                    +---------+---------+
                              |
                              v
                    +-------------------+
                    |  PacketRecord[]   |
                    +---------+---------+
                              |
                              |
                              |                 +----------------------+
                              |                 |   PCAP / PCAPNG B    |
                              |                 +----------+-----------+
                              |                            |
                              |                            v
                              |                  +-------------------+
                              |                  |   TShark Reader   |
                              |                  +---------+---------+
                              |                            |
                              |                            v
                              |                  +-------------------+
                              |                  |  PacketRecord[]   |
                              |                  +---------+---------+
                              |                            |
                              +-------------+--------------+
                                            |
                                            v
                              +-----------------------------+
                              | Exact Packet Correlation    |
                              | fingerprint -> candidates   |
                              +-------------+---------------+
                                            |
                         +------------------+------------------+
                         |                                     |
                         v                                     v
               +-------------------+                 +-------------------+
               | Exact Matched     |                 | Exact Unmatched   |
               | Packets           |                 | A / B             |
               +---------+---------+                 +---------+---------+
                         |                                     |
                         |                                     v
                         |                         +-----------------------+
                         |                         | TCP Sequence-Range    |
                         |                         | Reconciliation        |
                         |                         +-----------+-----------+
                         |                                     |
                         |                          +----------+----------+
                         |                          |                     |
                         |                          v                     v
                         |                   +-------------+      +-------------+
                         |                   | Reconciled  |      | Unresolved  |
                         |                   | Segmentation|      | Observations|
                         |                   +-------------+      +-------------+
                         |
                         +-----------------------+
                                                 |
                                                 v
                            +-----------------------------------+
                            | Evidence Analysis                 |
                            |                                   |
                            | - directional timing              |
                            | - timing distribution             |
                            | - capture-boundary proximity      |
                            | - packet-order changes            |
                            | - retransmission indicators       |
                            | - flow-control indicators         |
                            | - unresolved sequence coverage    |
                            +----------------+------------------+
                                             |
                                             v
                              +------------------------------+
                              | Structured Evidence /        |
                              | Diagnostic Findings          |
                              +--------------+---------------+
                                             |
                                             v
                              +------------------------------+
                              | Optional AI Explanation      |
                              | Evidence-grounded only       |
                              +------------------------------+
