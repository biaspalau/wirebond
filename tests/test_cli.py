from pathlib import Path

from wirebond.cli import validate_capture


def test_validate_missing_capture():
    valid, _, message = validate_capture("does-not-exist.pcap")

    assert valid is False
    assert "does not exist" in message


def test_validate_wrong_extension(tmp_path: Path):
    test_file = tmp_path / "capture.txt"
    test_file.write_text("not a packet capture")

    valid, _, message = validate_capture(str(test_file))

    assert valid is False
    assert "PCAP and PCAPNG" in message


def test_validate_pcap_extension(tmp_path: Path):
    test_file = tmp_path / "capture.pcap"
    test_file.write_bytes(b"dummy")

    valid, _, message = validate_capture(str(test_file))

    assert valid is True
    assert message == ""


def test_validate_pcapng_extension(tmp_path: Path):
    test_file = tmp_path / "capture.pcapng"
    test_file.write_bytes(b"dummy")

    valid, _, message = validate_capture(str(test_file))

    assert valid is True
    assert message == ""