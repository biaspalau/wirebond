# WireBond Manifest Library v1

## Overview
WireBond is an AI-assisted PCAP analysis platform.

Pipeline:
PCAP -> TShark/PyShark -> Feature Extraction -> Manifest Engine -> Correlation Engine -> AI Investigator -> RCA Report

## Setup
### Prerequisites
- Python 3.11+
- VS Code
- Wireshark/TShark
- PyShark
- Scapy
- Pandas
- Streamlit
- ChromaDB
- LlamaIndex
- Ollama

### Install
pip install pyshark scapy pandas numpy pyyaml streamlit chromadb llama-index

## VS Code Extensions
- Python
- Pylance
- Jupyter
- Docker
- GitLens
- YAML
- Markdown All in One
- REST Client

## Usage
1. Extract features from PCAP.
2. Load YAML manifests.
3. Evaluate detection rules.
4. Run correlation rules.
5. Send findings to AI investigator.
6. Generate RCA and TSG recommendations.
