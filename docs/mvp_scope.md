# WireBond v1.0 Scope

## Objective

WireBond v1.0 provides evidence-grounded packet-capture analysis for network performance, reliability, and security investigations.

The release focuses on deterministic analysis of TCP traffic using one or two PCAP/PCAPNG observation points.

The core objective is not to replace Wireshark or TShark. WireBond builds on TShark decoding to automate cross-capture correlation, preserve supporting packet evidence, and generate ranked diagnostic findings that remain inspectable by an analyst.

## Implemented Inputs

WireBond v1.0 accepts:

- PCAP
- PCAPNG

TShark is used as the packet-decoding engine.

## Implemented Analysis Modes

### Single-Capture Analysis

```bash
wirebond analyze capture.pcapng
```

Single-capture analysis provides traffic and TCP observations from one packet-capture point.

The current implementation summarizes:

- TCP, UDP, ICMP, and other traffic
- TCP connection counts
- retransmissions
- fast retransmissions
- out-of-order observations
- duplicate acknowledgements
- lost-segment analysis flags
- zero-window conditions
- window-full conditions
- TCP resets

A target IPv4 or IPv6 address can be selected with:

```bash
wirebond analyze capture.pcapng --ip 10.10.1.2
```

Single-capture observations are descriptive and are not automatically interpreted as proof of a particular network root cause.

### Dual-Capture Analysis

```bash
wirebond compare capture-a.pcapng capture-b.pcapng
```

The dual-capture workflow analyzes the same logical traffic observed at two packet-capture points.

Implemented processing includes:

- packet normalization
- TCP flow identification
- exact packet fingerprint matching
- repeated-fingerprint handling
- TCP sequence-range reconciliation
- capture-boundary classification
- matched-packet timing analysis
- directional timing analysis
- packet-order comparison
- separation of payload and ACK/control ordering
- unresolved packet-observation analysis
- deterministic evidence generation
- ranked diagnostic findings
- structured JSON reporting

Target-host filtering is available with:

```bash
wirebond compare \
    capture-a.pcapng \
    capture-b.pcapng \
    --ip 10.10.1.2
```

A structured report can be written with:

```bash
wirebond compare \
    capture-a.pcapng \
    capture-b.pcapng \
    --json-output wirebond-report.json
```

## Deterministic Finding Categories

The evaluated WireBond v1.0 findings engine supports:

1. latency
2. packet disappearance
3. duplication
4. reordering
5. insufficient evidence

These categories correspond to the deterministic held-out evaluation.

The finding engine uses explicit evidence rules and engineering thresholds. Scores represent evidence weights and are not probabilities.

## Packet Correlation

WireBond does not assume that frame numbers or timestamps are identical across capture points.

Initial TCP correlation uses packet-derived characteristics to identify candidate observations of the same logical packet.

Exact matching is followed by TCP sequence-range reconciliation. This allows WireBond to account for some segmentation or coalescing differences before classifying an observation as unresolved.

This distinction is important because an exact fingerprint mismatch does not necessarily represent network packet loss.

## Packet Disappearance

An observation that remains unresolved after sequence-range reconciliation can contribute evidence of packet disappearance.

Capture-boundary location is considered because packets near the beginning or end of a capture can be missing due to capture timing rather than network behavior.

Interior unresolved observations are therefore treated as stronger evidence than observations located near capture boundaries.

WireBond does not claim to identify the exact device, interface, queue, or router responsible for a packet disappearance without additional telemetry.

## Timing Analysis

WireBond calculates cross-capture timing statistics for matched packet observations.

The findings engine evaluates directional timing so that an impairment affecting one traffic direction is not hidden by combining both directions.

Reported timestamp differences are observations between capture points.

They should not automatically be interpreted as true one-way network delay when captures were collected on independent or unsynchronized clocks.

## Reordering

WireBond compares packet ordering across the two observation points.

Payload-bearing TCP packets are analyzed separately from ACK/control packets.

Payload ordering changes are treated as stronger evidence of data-path reordering. ACK/control ordering changes are retained as context but do not independently establish a reordering finding.

## Duplication

WireBond evaluates repeated packet observations and fingerprint multiplicity across capture points.

A difference in repeated observations can contribute duplication evidence, but duplicate observations are interpreted in the context of TCP behavior and capture artifacts.

## Evidence Model

WireBond separates observation from inference.

Examples of observations include:

- packet seen at Capture A
- packet seen at Capture B
- unresolved sequence range
- timestamp delta
- packet rank change
- capture-boundary proximity

A diagnostic finding is generated only after deterministic rules evaluate those observations.

Where applicable, findings preserve:

- category
- evidence strength
- evidence score
- supporting evidence
- weakening evidence
- alternative explanations
- recommended validation steps

## Evaluated Scope

The frozen deterministic v1 implementation was evaluated against nine held-out controlled impairment scenarios using eighteen newly generated captures.

The evaluated scenarios included:

- normal traffic
- 50 ms delay
- 100 ms delay
- 10% packet loss
- 5% duplication
- 10% reordering
- combined 5% loss and 250 ms delay
- combined 5% loss and 25 ms jitter
- combined 10% reordering and 5% loss

The final deterministic evaluation detected 11 of 12 required findings.

The implementation was frozen before the held-out captures were generated and was not retuned after the final results were observed.

## AI Scope

AI is not part of the authoritative WireBond v1.0 packet-analysis engine.

The repository contains a separate experimental pipeline that evaluates AI interpretation of sanitized packet-derived evidence.

The final experiment used three held-out cases, three context conditions, and three repetitions per condition for 27 responses.

The experiment evaluated whether operational context influenced AI interpretation while packet-derived evidence remained constant.

Results are treated as descriptive because of the small experiment size.

## Assumptions

The evaluated laboratory environment assumes:

- both capture points can observe the relevant logical traffic
- there is no NAT transformation between the evaluated observation points
- captures in the controlled testbed share sufficiently aligned timing
- TShark can decode the required packet metadata
- encrypted application payloads are not required for the evaluated transport analysis

Production deployments may violate these assumptions.

## Not Demonstrated by v1.0

WireBond v1.0 does not claim to have demonstrated:

- reduced analyst investigation time
- improved human analyst performance
- production-network accuracy
- universal packet-loss localization
- universal one-way latency measurement
- AI immunity to contextual bias
- autonomous network root-cause determination

A human analyst comparison was considered but removed from the final project scope because a meaningful study would require multiple participants, controlled experience levels, standardized tasks, repeated trials, timing measurements, and safeguards against learning effects.

## Out of Scope for v1.0

The following capabilities are not implemented and evaluated as WireBond v1.0 deterministic findings:

- BGP diagnosis
- MPLS path diagnosis
- complete IPv4-over-IPv6 troubleshooting
- DSCP or MPLS traffic-class diagnosis
- MTU and fragmentation diagnosis
- DDoS detection
- beaconing detection
- full intrusion-detection-system replacement
- live packet capture
- TLS payload decryption
- automatic NAT correlation
- autonomous remediation
- cloud-provider telemetry integration
- complete routing-control-plane reconstruction

These remain potential future extensions.

## Design Principle

WireBond follows a deterministic-first design:

```text
packet observation
        |
deterministic measurement
        |
evidence
        |
ranked finding
        |
optional interpretation
```

Packet evidence must exist before a diagnostic finding is produced.

AI, when evaluated, operates as a secondary interpretation layer and is not treated as a source of packet truth.