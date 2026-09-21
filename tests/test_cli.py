"""Tests for WireBond CLI helper functions."""

import argparse
from pathlib import Path

import pytest

from wirebond.cli import argparse_ip, validate_capture_path


def test_missing_capture() -> None:
    with pytest.raises(ValueError):
        validate_capture_path("/definitely/not/here.pcap")


def test_wrong_extension(tmp_path: Path) -> None:
    path = tmp_path / "capture.txt"
    path.write_text("hello")

    with pytest.raises(ValueError):
        validate_capture_path(str(path))


def test_pcap_extension_is_accepted_at_path_layer(tmp_path: Path) -> None:
    path = tmp_path / "capture.pcap"
    path.write_bytes(b"dummy")

    result = validate_capture_path(str(path))

    assert result == path


def test_pcapng_extension_is_accepted_at_path_layer(
    tmp_path: Path,
) -> None:
    path = tmp_path / "capture.pcapng"
    path.write_bytes(b"dummy")

    result = validate_capture_path(str(path))

    assert result == path


def test_argparse_valid_ipv4() -> None:
    assert argparse_ip("10.10.2.2") == "10.10.2.2"


def test_argparse_invalid_ip() -> None:
    with pytest.raises(argparse.ArgumentTypeError):
        argparse_ip("999.1.2.3")





# from pathlib import Path

# from wirebond.cli import validate_capture


# def test_validate_missing_capture():
#     valid, _, message = validate_capture("does-not-exist.pcap")

#     assert valid is False
#     assert "does not exist" in message


# def test_validate_wrong_extension(tmp_path: Path):
#     test_file = tmp_path / "capture.txt"
#     test_file.write_text("not a packet capture")

#     valid, _, message = validate_capture(str(test_file))

#     assert valid is False
#     assert "PCAP and PCAPNG" in message


# def test_validate_pcap_extension(tmp_path: Path):
#     test_file = tmp_path / "capture.pcap"
#     test_file.write_bytes(b"dummy")

#     valid, _, message = validate_capture(str(test_file))

#     assert valid is True
#     assert message == ""


# def test_validate_pcapng_extension(tmp_path: Path):
#     test_file = tmp_path / "capture.pcapng"
#     test_file.write_bytes(b"dummy")

#     valid, _, message = validate_capture(str(test_file))

#     assert valid is True
#     assert message == ""
