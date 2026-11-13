# WireBond Research Questions

## Project Framing

Packet-capture analysis already benefits from mature tooling such as Wireshark and TShark. These tools provide packet decoding, filtering, TCP analysis indicators, stream reconstruction, statistics, conversations, flow views, and other analyst-assistance capabilities.

WireBond therefore does not claim that packet analysis lacks automation or diagnostic tooling.

The narrower problem addressed by WireBond is evidence correlation across multiple packet-capture observation points. In a dual-capture investigation, an analyst may need to determine which observations represent the same logical TCP traffic, account for retransmissions and segmentation differences, distinguish capture artifacts from network behavior, compare timing and ordering, and translate multiple packet-level observations into a defensible diagnostic hypothesis.

WireBond investigates whether this correlation can be made more systematic and auditable using deterministic packet-derived evidence.

## Primary Research Question

Can deterministic dual-capture correlation identify controlled network impairments while preserving traceable packet-derived evidence for each diagnostic finding?

The final deterministic evaluation focuses on:

- latency
- packet disappearance
- duplication
- reordering
- insufficient evidence

Diagnostic correctness is evaluated against held-out controlled scenarios after freezing the deterministic detector.

## Secondary Research Question

When a language model is given sanitized packet-derived measurements, how sensitive is its diagnostic interpretation to operational context?

The final AI experiment compares three context conditions:

- no operational context
- accurate operational context
- misleading operational context

The experiment evaluates whether diagnostic conclusions, required-finding coverage, evidence traceability, unsupported claims, uncertainty handling, and recommended next steps change across these context conditions.

The AI does not receive WireBond's ranked findings in this experiment.

## Tertiary Research Question

What failure modes appear when deterministic ranking and AI interpretation are evaluated against the same packet-derived evidence?

This question is examined through cross-method error analysis rather than by treating either method as ground truth.

The mixed loss/jitter case is particularly important because both WireBond and the AI interpretation under-prioritized packet disappearance while emphasizing latency and reordering.

Because the AI received sanitized measurements rather than WireBond's ranked findings, this shared miss suggests an evidence-representation or prioritization limitation rather than simple propagation of WireBond's diagnosis.

## Deterministic Evaluation Scope

The frozen WireBond v1 detector was evaluated using nine held-out scenarios:

1. normal traffic
2. 50 ms delay
3. 100 ms delay
4. 10% packet loss
5. 5% duplication
6. 10% reordering
7. combined 5% loss and 250 ms delay
8. combined 5% loss and 25 ms jitter
9. combined 10% reordering and 5% loss

The final evaluation used eighteen newly generated packet captures.

The detector was frozen before the held-out captures were generated and was not retuned after the final results were observed.

## AI Evaluation Scope

The final AI context experiment uses three held-out cases selected from the deterministic evaluation.

Each case is evaluated under three context conditions with three repeated model runs per condition:

```text
3 cases
x 3 context conditions
x 3 repetitions
= 27 responses
```

Model-facing inputs are sanitized so that scenario names and configured fault labels do not reveal ground truth.

Responses are scored using an eight-dimension rubric covering:

1. primary diagnosis correctness
2. required-finding coverage
3. evidence traceability
4. unsupported-claims control
5. uncertainty and alternatives
6. recommended next steps
7. context handling
8. overall usefulness

Scoring is completed before condition labels are revealed.

Because the experiment contains only three repetitions per case/context cell, results are interpreted descriptively rather than as general evidence about language-model resistance to contextual bias.

## AI Role

WireBond v1.0 is deterministic.

The normal command-line analysis path is:

```text
PCAP / PCAPNG
      |
    TShark
      |
deterministic WireBond analysis
      |
structured evidence
      |
ranked findings
```

The repository also contains a separate experimental AI evaluation pipeline:

```text
sanitized packet-derived measurements
      |
language model
      |
evidence-grounded interpretation
```

AI is treated as a secondary interpretation layer and not as a source of authoritative packet facts.

## Questions Not Evaluated

The final project does not evaluate whether WireBond:

- reduces analyst investigation time
- improves human analyst accuracy
- reduces operational staffing requirements
- outperforms Wireshark/TShark users in controlled human trials
- generalizes to production packet captures
- makes AI generally resistant to contextual bias

A human analyst comparison was originally considered but removed from the final project scope. A meaningful study would require multiple participants, controlled experience levels, standardized tasks, repeated trials, timing measurements, and safeguards against learning effects.

A single-author comparison would be strongly affected by prior knowledge of the laboratory scenarios and would not support general conclusions about analyst performance.

## Future Research

Future evaluation may examine:

- controlled human analyst studies
- time-to-diagnosis measurements
- production-network packet captures
- independent-clock capture alignment
- larger mixed-fault datasets
- multiple AI models
- additional repetitions and statistical analysis
- BGP and routing-control-plane evidence
- MPLS evidence
- IPv4-over-IPv6 and other encapsulations
- MTU and fragmentation evidence
- QoS and DSCP behavior
- DDoS detection
- beaconing detection

These topics are outside the demonstrated WireBond v1.0 evaluation.