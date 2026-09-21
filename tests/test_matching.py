"""Tests for cross-capture packet matching."""

from wirebond.analysis.matching import (
    MatchingConfig,
    compare_packets,
    fingerprint_count_differences,
)
from wirebond.models import PacketRecord


def test_fingerprint_count_difference_detects_extra_b_observation() -> None:
    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
    )

    packets_b = [
        tcp_packet(
            frame=100,
            timestamp=1.001,
            capture_id="b",
        ),
        tcp_packet(
            frame=101,
            timestamp=1.002,
            capture_id="b",
        ),
    ]

    differences = fingerprint_count_differences(
        [packet_a],
        packets_b,
    )

    assert len(differences) == 1

    count_a, count_b = next(iter(differences.values()))

    assert count_a == 1
    assert count_b == 2

def tcp_packet(
    *,
    frame: int,
    timestamp: float,
    capture_id: str,
    seq: int = 1000,
    ack: int = 2000,
    ip_id: int = 100,
    payload_length: int = 1448,
) -> PacketRecord:
    return PacketRecord(
        frame_number=frame,
        timestamp=timestamp,
        capture_id=capture_id,
        src_ip="10.10.1.2",
        dst_ip="10.10.2.2",
        protocol="TCP",
        src_port=50000,
        dst_port=5201,
        payload_length=payload_length,
        tcp_seq=seq,
        tcp_ack=ack,
        tcp_flags="0x0010",
        attributes={
            "ip_id": ip_id,
        },
    )


def test_single_packet_matches() -> None:
    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
    )

    packet_b = tcp_packet(
        frame=99,
        timestamp=1.002,
        capture_id="b",
    )

    result = compare_packets(
        [packet_a],
        [packet_b],
    )

    assert result.matched_count == 1
    assert result.only_a_count == 0
    assert result.only_b_count == 0


def test_packet_missing_from_b_goes_to_only_a() -> None:
    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
    )

    result = compare_packets(
        [packet_a],
        [],
    )

    assert result.matched_count == 0
    assert result.only_a_count == 1
    assert result.only_b_count == 0


def test_packet_existing_only_at_b_goes_to_only_b() -> None:
    packet_b = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="b",
    )

    result = compare_packets(
        [],
        [packet_b],
    )

    assert result.matched_count == 0
    assert result.only_a_count == 0
    assert result.only_b_count == 1


def test_identical_fingerprints_match_one_to_one() -> None:
    packets_a = [
        tcp_packet(
            frame=1,
            timestamp=1.000,
            capture_id="a",
        ),
        tcp_packet(
            frame=2,
            timestamp=2.000,
            capture_id="a",
        ),
    ]

    packets_b = [
        tcp_packet(
            frame=100,
            timestamp=1.001,
            capture_id="b",
        ),
        tcp_packet(
            frame=101,
            timestamp=2.001,
            capture_id="b",
        ),
    ]

    result = compare_packets(
        packets_a,
        packets_b,
    )

    assert result.matched_count == 2

    frame_pairs = [
        (
            match.packet_a.frame_number,
            match.packet_b.frame_number,
        )
        for match in result.matched
        if match.packet_a and match.packet_b
    ]

    assert frame_pairs == [
        (1, 100),
        (2, 101),
    ]


def test_duplicate_at_b_leaves_one_extra_packet() -> None:
    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
    )

    packets_b = [
        tcp_packet(
            frame=100,
            timestamp=1.001,
            capture_id="b",
        ),
        tcp_packet(
            frame=101,
            timestamp=1.002,
            capture_id="b",
        ),
    ]

    result = compare_packets(
        [packet_a],
        packets_b,
    )

    assert result.matched_count == 1
    assert result.only_b_count == 1


def test_different_ip_ids_do_not_match() -> None:
    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
        ip_id=100,
    )

    packet_b = tcp_packet(
        frame=100,
        timestamp=1.001,
        capture_id="b",
        ip_id=101,
    )

    result = compare_packets(
        [packet_a],
        [packet_b],
    )

    assert result.matched_count == 0
    assert result.only_a_count == 1
    assert result.only_b_count == 1


def test_candidate_outside_time_window_does_not_match() -> None:
    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
    )

    packet_b = tcp_packet(
        frame=100,
        timestamp=20.000,
        capture_id="b",
    )

    result = compare_packets(
        [packet_a],
        [packet_b],
        config=MatchingConfig(
            max_forward_seconds=5.0,
        ),
    )

    assert result.matched_count == 0


def test_non_tcp_packets_are_skipped() -> None:
    icmp_a = PacketRecord(
        frame_number=1,
        timestamp=1.0,
        capture_id="a",
        src_ip="10.10.1.2",
        dst_ip="10.10.2.2",
        protocol="ICMP",
    )

    result = compare_packets(
        [icmp_a],
        [],
    )

    assert result.eligible_a == 0
    assert result.skipped_a == 1


def test_transit_time_is_recorded() -> None:
    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
    )

    packet_b = tcp_packet(
        frame=100,
        timestamp=1.025,
        capture_id="b",
    )

    result = compare_packets(
        [packet_a],
        [packet_b],
    )

    assert result.matched_count == 1

    transit = result.matched[0].transit_time_seconds

    assert transit is not None
    assert abs(transit - 0.025) < 0.000001
