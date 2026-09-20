"""Integration tests against a real WireBond lab capture."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest

from wirebond.config import AnalysisConfig
from wirebond.ingest.tshark import TsharkReader


def _find_test_capture() -> Path | None:
    """Locate a normal lab capture or use an explicit environment variable."""
    explicit = os.environ.get("WIREBOND_TEST_PCAP")

    if explicit:
        path = Path(explicit)

        if path.exists():
            return path

    candidates = [
        Path("lab/generated/normal/capture_A_normal_1.pcap"),
        Path("lab/generated/normal/capture_B_normal_1.pcap"),
    ]

    for candidate in candidates:
        if candidate.exists():
            return candidate

    return None


@pytest.mark.integration
def test_real_capture_can_be_read() -> None:
    if shutil.which("tshark") is None:
        pytest.skip("TShark is not installed.")

    capture = _find_test_capture()

    if capture is None:
        pytest.skip("No WireBond normal lab capture found.")

    reader = TsharkReader()

    validation = reader.validate(capture)

    assert validation.valid
    assert not validation.empty


@pytest.mark.integration
def test_target_ip_returns_packets() -> None:
    if shutil.which("tshark") is None:
        pytest.skip("TShark is not installed.")

    capture = _find_test_capture()

    if capture is None:
        pytest.skip("No WireBond normal lab capture found.")

    target_ip = os.environ.get(
        "WIREBOND_TEST_IP",
        "10.10.2.2",
    )

    reader = TsharkReader()

    packets = list(
        reader.read_packets(
            capture,
            capture_id="test",
            config=AnalysisConfig(target_ip=target_ip),
        )
    )

    assert len(packets) > 0

    assert all(
        packet.src_ip == target_ip or packet.dst_ip == target_ip
        for packet in packets
        if packet.src_ip is not None or packet.dst_ip is not None
    )
