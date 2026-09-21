"""Integration tests for WireBond cross-capture matching."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

from wirebond.analysis.matching import compare_packets
from wirebond.config import AnalysisConfig
from wirebond.ingest.tshark import TsharkReader


def _capture_pair() -> tuple[Path, Path] | None:
    explicit_a = os.environ.get("WIREBOND_TEST_PCAP_A")
    explicit_b = os.environ.get("WIREBOND_TEST_PCAP_B")

    if explicit_a and explicit_b:
        path_a = Path(explicit_a)
        path_b = Path(explicit_b)

        if path_a.exists() and path_b.exists():
            return path_a, path_b

    candidates = [
        (
            Path("lab/generated/normal/capture_A_normal_1.pcap"),
            Path("lab/generated/normal/capture_B_normal_1.pcap"),
        ),
        (
            Path("lab/generated/normal/capture_A_normal_1.pcapng"),
            Path("lab/generated/normal/capture_B_normal_1.pcapng"),
        ),
    ]

    for path_a, path_b in candidates:
        if path_a.exists() and path_b.exists():
            return path_a, path_b

    return None


@pytest.mark.integration
def test_normal_capture_pair_has_matching_tcp_packets() -> None:
    if shutil.which("tshark") is None:
        pytest.skip("TShark is not installed.")

    pair = _capture_pair()

    if pair is None:
        pytest.skip("Normal WireBond capture pair not found.")

    capture_a, capture_b = pair

    target_ip = os.environ.get(
        "WIREBOND_TEST_IP",
        "10.10.2.2",
    )

    reader = TsharkReader()
    config = AnalysisConfig(target_ip=target_ip)

    packets_a = list(
        reader.read_packets(
            capture_a,
            capture_id="capture_a",
            config=config,
        )
    )

    packets_b = list(
        reader.read_packets(
            capture_b,
            capture_id="capture_b",
            config=config,
        )
    )

    comparison = compare_packets(
        packets_a,
        packets_b,
    )

    assert comparison.eligible_a > 0
    assert comparison.eligible_b > 0
    assert comparison.matched_count > 0
