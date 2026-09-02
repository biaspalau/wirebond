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
```

## Environment check
wirebond doctor

## Analyze Capture

wirebond analyze capture.pcap