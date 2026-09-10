# WireBond MVP Scope

## Objective

WireBond performs evidence-grounded analysis of PCAP and PCAPNG
network captures and identifies likely network reliability,
performance, protocol, and operational-security problems.

WireBond supports both single-point packet analysis and comparison of
captures collected from multiple network observation points.

---

## Supported Input

- PCAP
- PCAPNG

---

## Initial Protocols

- Ethernet
- IPv4
- IPv6 metadata
- TCP
- UDP
- ICMP
- DNS
- HTTP metadata
- TLS transport metadata

---

## Diagnostic Categories

1. Latency and timing anomalies
2. Packet loss and retransmission behavior
3. Packet reordering and duplication
4. TCP connection health
5. TCP flow-control anomalies
6. MTU and fragmentation issues
7. Path and routing anomalies (IP/MPLS/BGP)
8. Security behavior and packet misuse:
    - DDoS/flooding
    - Beaconing

---

## Single-Capture Analysis

The command:

    wirebond analyze capture.pcapng

performs analysis using evidence visible from one packet observation point.

Single-capture analysis may identify symptoms such as:

- retransmissions
- duplicate acknowledgements
- packet reordering
- TCP resets
- connection failures
- RTT changes
- zero-window conditions
- fragmentation
- ICMP errors
- suspicious connection behavior

Single-capture conclusions must distinguish direct observations from
inferred root causes.

---

## Multi-Capture Analysis

The command:

    wirebond compare capture-a.pcapng capture-b.pcapng

compares captures collected at different network observation points.

The initial multi-capture model assumes:

- the same traffic is observable in both captures;
- there is no NAT between capture points;
- capture clocks may have a constant time offset;
- frame numbers may differ;
- TLS payload decryption is not required.

Packets will be correlated using network and transport-layer fingerprints
rather than timestamps or frame numbers alone.

Initial cross-point analysis will support:

- packet-loss localization
- transit-delay estimation
- packet reordering
- packet duplication
- TTL or Hop-Limit changes
- DSCP changes
- MPLS traffic-class changes when observable
- protocol encapsulation changes

Example:

    Packet visible at Capture A
             +
    Packet absent at Capture B
             =
    Evidence that the packet disappeared between observation points

WireBond must not claim which specific router or queue dropped the packet
unless additional supporting telemetry is available.

---

## Protocol Stack Preservation

WireBond must preserve nested protocol information rather than assuming
one network-layer header per packet.

Examples include:

    Ethernet
    IPv4
    TCP

and:

    Ethernet
    IPv6
    IPv4
    TCP

and:

    Ethernet
    MPLS
    MPLS
    IPv4
    TCP

This enables future troubleshooting of encapsulated and service-provider
network traffic.

---

## Future Protocol Analysis

The WireBond architecture shall support future analyzers for:

- BGP
- MPLS
- IPv4-over-IPv6 and other nested IP encapsulation
- QoS / DSCP / MPLS-TC behavior
- routing-control-plane events

These analyzers are not required for the initial transport-analysis MVP.

---

## Design Principle

WireBond distinguishes observed evidence from inferred root cause.

Packet observations must exist before a diagnosis can be generated.

Every significant diagnosis should contain, where applicable:

- affected flow
- severity
- confidence
- supporting evidence
- capture point
- packet numbers
- timestamps
- alternative explanations
- Wireshark validation filter

---

## Out of Scope for Initial MVP

- live capture
- TLS payload decryption
- full IDS replacement
- autonomous remediation
- cloud-provider APIs
- proprietary datasets
- automatic NAT correlation
- complete BGP best-path reconstruction