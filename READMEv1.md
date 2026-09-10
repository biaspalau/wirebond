## WireBond

**Evidence-Grounded Automated Packet Capture Analysis for Network Performance, Reliability, and Security Diagnostics**

WireBond is a Georgia Tech CS6727 Cyber Security Practicum project focused on automating packet-capture analysis.

The project is designed to analyze PCAP and PCAPNG files and identify network reliability, performance, routing, protocol, and operational-security problems using deterministic packet evidence.

WireBond supports two primary analysis modes:

```text
Single Capture Analysis
    wirebond analyze capture.pcapng

Dual Capture Analysis
    wirebond compare capture-a.pcapng capture-b.pcapng
```

## The long-term objective is to help network engineers quickly identify and explain problems such as:

- packet loss
- retransmissions
- excessive latency
- packet reordering
- duplicate packets
- TCP connection failures
- TCP resets
- TCP zero-window conditions
- MTU and fragmentation problems
- routing/path anomalies
- packet marking changes
- suspicious connection behavior
- QoS / best-effort packet loss
- encapsulation changes
- BGP control-plane problems
- MPLS behavior

## Project Design Principle

OBSERVATION
from
INFERENCE

```
WireBond should never claim more than the packet evidence supports.
Every major diagnosis should eventually contain:
- affected flow
- severity
- confidence
- supporting evidence
- packet numbers
- timestamps
- capture point
- alternative explanations
- Wireshark validation filter where possible
AI components may summarize WireBond findings, but AI is not considered an authoritative source of packet evidence.
```

## High-level Architecture 

                    WIREBOND
                       |
          +------------+------------+
          |                         |
          v                         v
    Single Capture              Dual Capture
       ANALYZE                    COMPARE
          |                         |
          v                         v
      TShark                    TShark
          |                         |
          v                         v
   Packet Records             Packet Records
          |                         |
          |                         |
          +-----------+-------------+
                      |
                      v
                Evidence Engine
                      |
                      v
              Correlation Engine
                      |
                      v
               Ranked Findings

## Dual-capture mode is intended to answer questions such as:

```
Was the packet visible at observation point A?
Was the same packet visible at observation point B?

If yes:
    How long did it take?

If no:
    Did it disappear between A and B?

Did:
- TTL change?
- DSCP change?
- MPLS traffic class change?
- packet ordering change?
- packet duplication occur?
- encapsulation change?
```               


## Development Platform

Windows 11
|
+-- VS Code
|
+-- Wireshark GUI
|
+-- WSL2 Ubuntu
    |
    +-- Python
    +-- Git
    +-- TShark
    +-- iproute2
    +-- tcpdump
    +-- WireBond source code