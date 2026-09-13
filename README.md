# WireBond

Evidence-Grounded Automated Packet Capture Analysis for Network
Performance, Reliability, and Security Diagnostics.

## Status

CS6727 Cyber Security Practicum prototype.

Current milestone: Week 1 — architecture and development environment.

## Development Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pip install --upgrade pip setuptools wheel

sudo apt update

sudo apt install -y \
    iperf3 \
    tcpdump \
    jq \
    ethtool \
  
```

## Environment check

wirebond --version
wirebond doctor
pytest -v
wirebond analyze tests/data/test.pcap

## Analyze Capture

wirebond analyze capture.pcap




========================================
                         WireBond v0.1
                              │
              ┌───────────────┴───────────────┐
              │                               │
       Environment validated             PCAP accepted
              │                               │
            TShark                         File layer
              │
              └───────────────┬───────────────┘
                              │
                       Core data model
                              │
               ┌──────────────┼──────────────┐
               │              │              │
             Packet          Evidence       Finding
               │              │              │
               └──────────────┴──────────────┘
                              │
                     Ready for Week 2                         WireBond v0.1
                              │
              ┌───────────────┴───────────────┐
              │                               │
       Environment validated             PCAP accepted
              │                               │
            TShark                         File layer
              │
              └───────────────┬───────────────┘
                              │
                       Core data model
                              │
               ┌──────────────┼──────────────┐
               │              │              │
             Packet          Evidence       Finding
               │              │              │
               └──────────────┴──────────────┘
                              │
                     Ready for Week 2