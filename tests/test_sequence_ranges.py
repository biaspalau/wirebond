"""Tests for TCP sequence-range reconciliation."""

from wirebond.analysis.sequence_ranges import reconcile_sequence_ranges
from wirebond.models import (
    MatchedPacket,
    PacketFingerprint,
    PacketRecord,
)


def tcp_packet(
    *,
    frame: int,
    timestamp: float,
    capture_id: str,
    seq: int,
    length: int,
    attributes: dict | None = None,
) -> PacketRecord:
    """Create a simple TCP payload packet for reconciliation tests."""

    return PacketRecord(
        frame_number=frame,
        timestamp=timestamp,
        capture_id=capture_id,
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        protocol="TCP",
        src_port=50000,
        dst_port=5201,
        tcp_seq=seq,
        tcp_ack=1,
        tcp_flags="0x0018",
        payload_length=length,
        attributes=attributes or {},
    )


def fingerprint_for(
    packet: PacketRecord,
) -> PacketFingerprint:
    """Create a fingerprint matching the supplied test packet."""

    return PacketFingerprint(
        protocol="TCP",
        src_ip=packet.src_ip,
        dst_ip=packet.dst_ip,
        src_port=packet.src_port,
        dst_port=packet.dst_port,
        tcp_seq=packet.tcp_seq,
        tcp_ack=packet.tcp_ack,
        tcp_flags=packet.tcp_flags,
        payload_length=packet.payload_length,
        ip_id=None,
    )


def matched_pair(
    *,
    packet_a: PacketRecord,
    packet_b: PacketRecord,
    transit_time_seconds: float = 0.050,
) -> MatchedPacket:
    """Create an exact matched A/B packet pair."""

    return MatchedPacket(
        fingerprint=fingerprint_for(
            packet_a
        ),
        packet_a=packet_a,
        packet_b=packet_b,
        transit_time_seconds=(
            transit_time_seconds
        ),
    )


def test_one_large_a_packet_is_reconciled_by_multiple_b_packets() -> None:
    """Multiple smaller B packets may fully cover one larger A packet."""

    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
        seq=1000,
        length=3000,
    )

    packets_b = [
        tcp_packet(
            frame=10,
            timestamp=1.050,
            capture_id="b",
            seq=1000,
            length=1000,
        ),
        tcp_packet(
            frame=11,
            timestamp=1.051,
            capture_id="b",
            seq=2000,
            length=1000,
        ),
        tcp_packet(
            frame=12,
            timestamp=1.052,
            capture_id="b",
            seq=3000,
            length=1000,
        ),
    ]

    result = reconcile_sequence_ranges(
        matched=[],
        only_a=[packet_a],
        only_b=packets_b,
    )

    assert result.reconciled_a_count == 1
    assert result.reconciled_b_count == 3

    assert result.unresolved_a_count == 0
    assert result.unresolved_b_count == 0


def test_partial_range_is_not_reconciled() -> None:
    """Partial downstream coverage must not reconcile the larger A packet."""

    packet_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
        seq=1000,
        length=3000,
    )

    packet_b = tcp_packet(
        frame=10,
        timestamp=1.050,
        capture_id="b",
        seq=1000,
        length=1000,
    )

    result = reconcile_sequence_ranges(
        matched=[],
        only_a=[packet_a],
        only_b=[packet_b],
    )

    # A covers [1000, 4000).
    #
    # B covers only [1000, 2000), so B cannot completely
    # explain the much larger A observation.

    assert result.reconciled_a_count == 0
    assert result.unresolved_a_count == 1

    # In the opposite direction, however, A fully covers B.
    #
    # Therefore the smaller B observation can legitimately be
    # reconciled using the larger A observation.

    assert result.reconciled_b_count == 1
    assert result.unresolved_b_count == 0


def test_matched_b_packet_can_complete_a_range_coverage() -> None:
    """An exact-matched B packet may complete coverage for unmatched A."""

    # Unmatched A observation:
    #
    #     [1000, 3000)
    #
    # The unmatched B packet covers only the first half:
    #
    #     [1000, 2000)
    #
    # An already exact-matched B packet covers:
    #
    #     [2000, 3000)
    #
    # Together, downstream B observations prove that the complete
    # A-side TCP byte range was observed downstream.

    unresolved_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
        seq=1000,
        length=2000,
    )

    only_b = tcp_packet(
        frame=10,
        timestamp=1.050,
        capture_id="b",
        seq=1000,
        length=1000,
    )

    matched_a = tcp_packet(
        frame=20,
        timestamp=1.001,
        capture_id="a",
        seq=2000,
        length=1000,
    )

    matched_b = tcp_packet(
        frame=30,
        timestamp=1.051,
        capture_id="b",
        seq=2000,
        length=1000,
    )

    match = matched_pair(
        packet_a=matched_a,
        packet_b=matched_b,
    )

    result = reconcile_sequence_ranges(
        matched=[match],
        only_a=[unresolved_a],
        only_b=[only_b],
    )

    assert result.reconciled_a_count == 1
    assert result.unresolved_a_count == 0


def test_matched_b_partial_coverage_is_not_enough() -> None:
    """Matched B candidates must still provide complete byte coverage."""

    # A:
    #
    #     [1000, 4000)
    #
    # only-B:
    #
    #     [1000, 2000)
    #
    # matched-B:
    #
    #     [2000, 3000)
    #
    # The final range [3000, 4000) is absent.
    #
    # The packet must therefore remain unresolved.

    unresolved_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
        seq=1000,
        length=3000,
    )

    only_b = tcp_packet(
        frame=10,
        timestamp=1.050,
        capture_id="b",
        seq=1000,
        length=1000,
    )

    matched_a = tcp_packet(
        frame=20,
        timestamp=1.001,
        capture_id="a",
        seq=2000,
        length=1000,
    )

    matched_b = tcp_packet(
        frame=30,
        timestamp=1.051,
        capture_id="b",
        seq=2000,
        length=1000,
    )

    match = matched_pair(
        packet_a=matched_a,
        packet_b=matched_b,
    )

    result = reconcile_sequence_ranges(
        matched=[match],
        only_a=[unresolved_a],
        only_b=[only_b],
    )

    assert result.reconciled_a_count == 0
    assert result.unresolved_a_count == 1


def test_matched_b_retransmission_does_not_complete_coverage() -> None:
    """A retransmission-marked matched B packet must not complete coverage."""

    # A:
    #
    #     [1000, 3000)
    #
    # only-B provides:
    #
    #     [1000, 2000)
    #
    # The only candidate for:
    #
    #     [2000, 3000)
    #
    # is marked as a retransmission.
    #
    # WireBond's conservative reconciliation policy excludes that
    # retransmission candidate, so A must remain unresolved.

    unresolved_a = tcp_packet(
        frame=1,
        timestamp=1.000,
        capture_id="a",
        seq=1000,
        length=2000,
    )

    only_b = tcp_packet(
        frame=10,
        timestamp=1.050,
        capture_id="b",
        seq=1000,
        length=1000,
    )

    matched_a = tcp_packet(
        frame=20,
        timestamp=1.001,
        capture_id="a",
        seq=2000,
        length=1000,
    )

    matched_b = tcp_packet(
        frame=30,
        timestamp=1.051,
        capture_id="b",
        seq=2000,
        length=1000,
        attributes={
            "tcp.analysis.retransmission": True,
        },
    )

    match = matched_pair(
        packet_a=matched_a,
        packet_b=matched_b,
    )

    result = reconcile_sequence_ranges(
        matched=[match],
        only_a=[unresolved_a],
        only_b=[only_b],
    )

    assert result.reconciled_a_count == 0
    assert result.unresolved_a_count == 1
