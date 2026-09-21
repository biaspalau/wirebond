from wirebond.analysis.sequence_ranges import reconcile_sequence_ranges
from wirebond.models import PacketRecord


def tcp_packet(
    *,
    frame: int,
    timestamp: float,
    capture_id: str,
    seq: int,
    length: int,
) -> PacketRecord:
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
        payload_length=length,
    )


def test_one_large_a_packet_is_reconciled_by_multiple_b_packets() -> None:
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
        )
    ]

    result = reconcile_sequence_ranges(
        matched=[],
        only_a=[packet_a],
        only_b=packets_b,
    )

    assert result.reconciled_a_count == 0
    assert result.unresolved_a_count == 1
