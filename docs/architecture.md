# WireBond Architecture

## Overview

WireBond is an evidence-grounded packet-analysis platform supporting:

1. single-capture analysis;
2. multi-capture packet correlation;
3. protocol and performance analysis;
4. reliability and operational-security diagnostics.

---

# Single-Capture Pipeline

    PCAP / PCAPNG
          |
          v
    TShark Decoder
          |
          v
    Protocol Layers
          |
          v
    Normalized Packet Records
          |
          v
    Flow Reconstruction
          |
          v
    Protocol Analyzers
          |
          v
    Evidence Ledger
          |
          v
    Correlation Engine
          |
          v
    Ranked Findings

---

# Multi-Capture Pipeline

             Capture A
                 |
                 v
          TShark Decoder
                 |
                 v
          Packet Records
                 |
                 |
                 v
          Packet Matcher
                 ^
                 |
                 |
          Packet Records
                 ^
                 |
          TShark Decoder
                 ^
                 |
             Capture B

The Packet Matcher produces matched and unmatched observations.

---

# Packet Correlation

Packets must not be matched by:

- frame number;
- capture timestamp alone.

Instead, packet fingerprints use stable network and transport attributes
where available.

For TCP this may include:

- protocol
- source address
- destination address
- source port
- destination port
- TCP sequence number
- TCP acknowledgement number
- TCP flags
- payload length
- IP identification where appropriate

---

# Clock Normalization

Two capture systems may have different clocks.

WireBond will eventually estimate the relative time offset using packets
successfully identified in both captures.

For matched packet P:

    delta(P) = timestamp_B(P) - timestamp_A(P)

A robust estimate across many matched packets can be used to calculate
capture-clock offset.

Initial MVP assumes approximately constant clock offset.

Clock drift is a future enhancement.

---

# Cross-Point Evidence

Examples include:

    PACKET_MISSING_AT_B
    PACKET_MISSING_AT_A
    TRANSIT_DELAY_SPIKE
    PACKET_REORDERED
    PACKET_DUPLICATED
    DSCP_CHANGED
    MPLS_TC_CHANGED
    TTL_DELTA_ANOMALY
    ENCAPSULATION_CHANGED

These evidence objects may contribute to higher-level findings.

Example:

    PACKET_MISSING_AT_B
              |
              |
    RETRANSMISSION_OBSERVED
              |
              v
       Probable Packet Loss

---

# Protocol Stack Model

WireBond preserves ordered protocol layers.

Example:

    Layer 0: Ethernet
    Layer 1: MPLS
    Layer 2: MPLS
    Layer 3: IPv4
    Layer 4: TCP

or:

    Layer 0: Ethernet
    Layer 1: IPv6
    Layer 2: IPv4
    Layer 3: TCP

This prevents the analysis engine from assuming a flat packet structure.

---

# Control-Plane Extensions

The architecture supports future analyzers for:

## BGP

Potential evidence:

- OPEN
- KEEPALIVE
- UPDATE
- WITHDRAW
- NOTIFICATION
- hold-timer failure
- session reset
- route churn

## MPLS

Potential evidence:

- label-stack changes
- MPLS TTL changes
- traffic-class changes
- unexpected stack depth
- label disappearance
- inner-packet behavior

---

# Evidence Principle

WireBond distinguishes observation from inference.

## Observed

Examples:

- TCP retransmission
- duplicate ACK
- TCP reset
- TTL value
- MPLS label
- DSCP value
- packet visible at Capture A
- packet absent at Capture B

## Inferred

Examples:

- probable packet loss
- likely receiver bottleneck
- possible routing anomaly
- probable packet remarking
- suspicious scanning behavior

Findings must be traceable to supporting Evidence objects.

---

# AI Trust Boundary

The deterministic analysis engine is authoritative for packet observations.

AI-generated explanations may summarize structured findings but may not
create packet evidence.

AI is therefore downstream from:

    packet parsing
    flow reconstruction
    evidence generation
    correlation

and not a replacement for them.