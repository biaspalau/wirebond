# WireBond Architecture

## Processing Pipeline

PCAP / PCAPNG
    |
    v
TShark Decoder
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
    |
    +---- JSON Report
    |
    +---- Streamlit UI
    |
    +---- Optional AI Explanation

## Trust Boundary

The deterministic analysis engine is authoritative for packet
observations.

AI-generated explanations may summarize structured findings but
may not create packet evidence.

## Evidence Principle

Observed:
- retransmission
- duplicate ACK
- RTT
- reset
- TTL
- fragmentation

Inferred:
- probable packet loss
- receiver bottleneck
- possible path anomaly
- suspicious network behavior

The system must clearly differentiate these.