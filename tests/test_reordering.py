from wirebond.analysis.reordering import detect_reordering
from wirebond.models import MatchedPacket, PacketFingerprint, PacketRecord


def packet(
    *,
    frame: int,
    capture_id: str,
) -> PacketRecord:
    return PacketRecord(
        frame_number=frame,
        timestamp=float(frame),
        capture_id=capture_id,
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        protocol="TCP",
        src_port=50000,
        dst_port=5201,
        tcp_seq=frame,
    )


def fingerprint(seq: int) -> PacketFingerprint:
    return PacketFingerprint(
        protocol="TCP",
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        src_port=50000,
        dst_port=5201,
        tcp_seq=seq,
        tcp_ack=None,
        tcp_flags=None,
        payload_length=0,
        ip_id=None,
    )


def make_match(
    frame_a: int,
    frame_b: int,
) -> MatchedPacket:
    return MatchedPacket(
        fingerprint=fingerprint(frame_a),
        packet_a=packet(
            frame=frame_a,
            capture_id="a",
        ),
        packet_b=packet(
            frame=frame_b,
            capture_id="b",
        ),
    )


def test_no_reordering() -> None:
    matches = [
        make_match(1, 10),
        make_match(2, 11),
        make_match(3, 12),
    ]

    result = detect_reordering(matches)

    assert result.inversion_count == 0
    assert result.packets_with_rank_change == 0


def test_reordering_detected() -> None:
    matches = [
        make_match(1, 10),
        make_match(2, 12),
        make_match(3, 11),
    ]

    result = detect_reordering(matches)

    assert result.inversion_count == 1
    assert result.packets_with_rank_change == 2
