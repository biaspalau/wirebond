"""Tests for WireBond packet fingerprints."""

from wirebond.analysis.fingerprints import packet_fingerprint
from wirebond.models import PacketRecord


def make_tcp_packet(
    *,
    frame_number: int = 1,
    timestamp: float = 1.0,
    capture_id: str = "capture_a",
    seq: int = 1000,
    ack: int = 2000,
    ip_id: int = 100,
) -> PacketRecord:
    return PacketRecord(
        frame_number=frame_number,
        timestamp=timestamp,
        capture_id=capture_id,
        src_ip="10.10.1.2",
        dst_ip="10.10.2.2",
        protocol="TCP",
        src_port=50000,
        dst_port=5201,
        payload_length=1448,
        tcp_seq=seq,
        tcp_ack=ack,
        tcp_flags="0x0010",
        attributes={
            "ip_id": ip_id,
        },
    )


def test_same_packet_at_two_capture_points_has_same_fingerprint() -> None:
    packet_a = make_tcp_packet(
        frame_number=10,
        timestamp=1.000,
        capture_id="capture_a",
    )

    packet_b = make_tcp_packet(
        frame_number=900,
        timestamp=1.002,
        capture_id="capture_b",
    )

    assert packet_fingerprint(packet_a) == packet_fingerprint(packet_b)


def test_frame_number_does_not_change_fingerprint() -> None:
    packet_a = make_tcp_packet(frame_number=1)
    packet_b = make_tcp_packet(frame_number=999)

    assert packet_fingerprint(packet_a) == packet_fingerprint(packet_b)


def test_timestamp_does_not_change_fingerprint() -> None:
    packet_a = make_tcp_packet(timestamp=1.0)
    packet_b = make_tcp_packet(timestamp=99.0)

    assert packet_fingerprint(packet_a) == packet_fingerprint(packet_b)


def test_different_ipv4_id_changes_fingerprint() -> None:
    original = make_tcp_packet(ip_id=100)
    retransmission = make_tcp_packet(ip_id=101)

    assert packet_fingerprint(original) != packet_fingerprint(retransmission)


def test_different_tcp_sequence_changes_fingerprint() -> None:
    packet_a = make_tcp_packet(seq=1000)
    packet_b = make_tcp_packet(seq=2448)

    assert packet_fingerprint(packet_a) != packet_fingerprint(packet_b)


def test_non_tcp_packet_is_not_currently_fingerprinted() -> None:
    packet = PacketRecord(
        frame_number=1,
        timestamp=1.0,
        capture_id="capture_a",
        src_ip="10.10.1.2",
        dst_ip="10.10.2.2",
        protocol="ICMP",
    )

    assert packet_fingerprint(packet) is None
