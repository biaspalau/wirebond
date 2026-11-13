# WireBond

**Evidence-grounded packet capture analysis for network performance, reliability, and security investigations.**

WireBond is a deterministic-first research prototype for analyzing one or two PCAP/PCAPNG files. It uses TShark for packet decoding and Python for packet normalization, TCP correlation, sequence-range reconciliation, timing analysis, packet-order analysis, and evidence-grounded diagnostic findings.

The project was developed as part of the Georgia Tech CS6727 Cyber Security Practicum.

## Status

**WireBond v1.0.0**

WireBond v1.0 focuses on deterministic analysis of TCP traffic across one or two packet-capture observation points.

The implemented dual-capture finding categories are:

- latency
- packet disappearance
- duplication
- reordering
- insufficient evidence

WireBond separates packet observations from diagnostic inference. An unmatched packet, timestamp difference, or ordering change is recorded as evidence and is not automatically treated as proof of a specific root cause.

## Design

The core analysis pipeline is:

```text
PCAP / PCAPNG
      |
      v
    TShark
      |
      v
Normalized packet records
      |
      v
TCP packet correlation
      |
      +---------------------------+
      |                           |
      v                           v
Exact matches              Exact unmatched
                                  |
                                  v
                       Sequence-range reconciliation
                                  |
                                  v
                        Unresolved observations
      |                           |
      +-------------+-------------+
                    |
                    v
           Evidence analysis
                    |
                    v
       Deterministic findings
                    |
                    v
         Console / JSON report
```

The deterministic analysis engine is the authoritative packet-evidence layer.

The repository also contains an experimental artificial intelligence (AI) evaluation pipeline. The WireBond v1.0 command-line interface does **not** call an AI model during normal packet analysis. AI was evaluated separately as a secondary interpretation layer over sanitized packet-derived evidence.

## Requirements

WireBond requires:

- Python 3.11 or newer
- TShark / Wireshark command-line tools

The laboratory and full `wirebond doctor` environment additionally use:

- `ip`
- `tc`
- `tcpdump`
- `iperf3`

On Ubuntu or Debian:

```bash
sudo apt update

sudo apt install -y \
    tshark \
    iproute2 \
    tcpdump \
    iperf3
```

## Installation

Clone the repository and create a Python virtual environment:

```bash
git clone https://github.com/biaspalau/wirebond.git
cd wirebond

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e .
```

Verify the installation:

```bash
wirebond --version
wirebond doctor
```

Expected release version:

```text
WireBond 1.0.0
```

For development and evaluation:

```bash
python -m pip install -e ".[dev]"

ruff check .
pytest -q
```

## Single-Capture Analysis

Analyze one PCAP or PCAPNG file:

```bash
wirebond analyze capture.pcap
```

Limit analysis to traffic involving a specific IPv4 or IPv6 address:

```bash
wirebond analyze capture.pcap --ip 10.10.1.2
```

Single-capture analysis reports traffic and TCP observations such as:

- packet counts
- TCP, UDP, ICMP, and other traffic
- TCP connection counts
- retransmissions
- fast retransmissions
- out-of-order observations
- duplicate acknowledgements
- lost-segment flags
- zero-window observations
- window-full observations
- TCP resets

These observations should not be interpreted as proof of a network root cause without supporting evidence.

## Dual-Capture Analysis

Compare captures collected at two observation points:

```bash
wirebond compare capture-a.pcap capture-b.pcap
```

Restrict the comparison to a target host:

```bash
wirebond compare \
    capture-a.pcap \
    capture-b.pcap \
    --ip 10.10.1.2
```

Write a structured JSON report:

```bash
wirebond compare \
    capture-a.pcap \
    capture-b.pcap \
    --json-output wirebond-report.json
```

The dual-capture pipeline performs:

```text
packet normalization
        |
exact TCP fingerprint matching
        |
sequence-range reconciliation
        |
capture-boundary classification
        |
directional timing analysis
        |
payload/control ordering analysis
        |
deterministic evidence scoring
        |
ranked diagnostic findings
```

The JSON report contains deterministic findings together with supporting evidence, weakening evidence, alternative explanations, and recommended validation steps.

## Correlation Model

WireBond does not correlate packets using frame numbers or timestamps alone.

TCP packets are first matched using transport-level packet characteristics. Exact unmatched observations are then evaluated using TCP sequence-range coverage so that segmentation and coalescing differences do not automatically appear as packet disappearance.

WireBond also separates payload-bearing packet reordering from ACK/control-packet ordering changes. This reduces the risk of interpreting secondary TCP behavior as evidence of data-path reordering.

## Observation Versus Inference

A core WireBond design principle is:

> Observed packet evidence and inferred network behavior are different things.

For example:

```text
Packet observed at Capture A
+
No corresponding observation at Capture B
=
Evidence of packet disappearance between observation points
```

This does not by itself identify a specific router, queue, interface, or device as the cause.

Similarly, a cross-capture timestamp difference is an observed timing delta. It should not be interpreted as true one-way network latency unless the capture clocks are sufficiently synchronized.

## Deterministic Evaluation

WireBond deterministic v1 was frozen before the final held-out captures were generated.

The final evaluation contained nine held-out impairment scenarios and eighteen newly generated packet captures.

Results:

| Metric | Result |
|---|---:|
| Required findings detected | 11 / 12 |
| Micro precision | 84.6% |
| Micro recall | 91.7% |
| Micro F1 | 88.0% |
| Macro F1 | 90.4% |
| Primary finding ranked Top-1 | 66.7% |
| Primary finding ranked Top-2 | 77.8% |
| Acceptable complete scenario set | 66.7% |

The primary remaining deterministic failure occurred in the mixed loss/jitter scenario. WireBond identified latency and reordering evidence but under-prioritized packet disappearance.

The detector was not retuned after viewing this held-out result.

Detailed final results are available under:

```text
evaluation/final/
```

## AI Evaluation

AI was evaluated separately from the deterministic WireBond engine.

The final experiment used:

```text
3 held-out cases
x 3 context conditions
x 3 repetitions
= 27 AI responses
```

The context conditions were:

- no operational context
- accurate operational context
- misleading operational context

The AI received sanitized packet-derived measurements rather than WireBond's ranked findings.

Results:

| Context | Mean rubric score | Required-finding recall | Context-driven errors |
|---|---:|---:|---:|
| None | 14.333 / 16 | 75.0% | 0 |
| Accurate | 14.667 / 16 | 75.0% | 0 |
| Misleading | 14.444 / 16 | 75.0% | 0 |

These results are descriptive. The experiment was small and does not demonstrate that language models are generally resistant to contextual bias.

The more important result was a shared evidence-prioritization failure: in the mixed loss/jitter case, both deterministic WireBond and the AI interpretation under-prioritized packet disappearance while emphasizing latency and reordering.

Because the AI did not receive WireBond's ranked findings, the shared miss suggests a limitation in evidence representation or prioritization rather than simple propagation of WireBond's diagnosis.

## Research Interpretation

The final results support a deterministic-first architecture:

```text
packet capture
     |
deterministic evidence
     |
ranked findings
     |
optional AI interpretation
```

AI can assist with explaining packet-derived evidence, but it is not treated as the authoritative diagnostic engine.

WireBond was **not** evaluated against human analysts for investigation speed or time-to-diagnosis. Reduced analyst effort remains a potential benefit rather than a demonstrated result.

## Limitations

WireBond v1.0 was evaluated in a controlled Linux namespace laboratory.

Important limitations include:

- synchronized captures generated on the same host
- relatively small and clean laboratory traffic
- empirical finding thresholds
- a limited number of impairment scenarios
- limited mixed-fault coverage
- no production-network capture corpus
- no NAT correlation
- no human-analyst comparison
- one AI model in the final context experiment
- no autonomous remediation

The deterministic timing findings should be interpreted cautiously when captures are collected on independently clocked systems.

## Future Work

Potential extensions include:

- improved packet-disappearance evidence prioritization
- independent-clock alignment and drift correction
- broader mixed-fault datasets
- production capture evaluation
- larger AI experiments and multiple models
- controlled human-analyst evaluation
- IPv4-over-IPv6 and other encapsulation analysis
- MPLS evidence
- BGP and routing-control-plane evidence
- DSCP and QoS analysis
- MTU and fragmentation analysis
- DDoS and beaconing detectors

These capabilities are not claimed as implemented or evaluated WireBond v1.0 features.

## Repository Structure

```text
wirebond/
├── src/wirebond/          Core WireBond implementation
├── tests/                 Unit and integration tests
├── docs/                  Architecture and project documentation
├── lab/                   Linux namespace laboratory
├── evaluation/            Deterministic and AI evaluation artifacts
├── pyproject.toml         Python project configuration
└── README.md
```

The final research artifacts, aggregate tables, figures, and cross-method comparison are preserved under:

```text
evaluation/final/
```

## Research Reproducibility

Two research-state tags preserve the evaluated implementation:

```text
wirebond-deterministic-v1
wirebond-final-evaluation-v1
```

`wirebond-deterministic-v1` identifies the frozen deterministic detector used before generation of the held-out evaluation data.

`wirebond-final-evaluation-v1` identifies the completed deterministic, AI context-bias, and cross-method evaluation state.

The `v1.0.0` software release is a cleaned public release built from that evaluated research state.