from wirebond.analysis.direction import (
    build_direction_statistics,
)
from wirebond.models import MatchedPacket, PacketFingerprint, PacketRecord


def packet(
    frame: int,
    timestamp: float,
    src: str,
    dst: str,
) -> PacketRecord:
    return PacketRecord(
        frame_number=frame,
        timestamp=timestamp,
        capture_id="test",
        src_ip=src,
        dst_ip=dst,
        protocol="TCP",
        src_port=1000,
        dst_port=2000,
        tcp_seq=frame,
    )


def fingerprint() -> PacketFingerprint:
    return PacketFingerprint(
        protocol="TCP",
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        src_port=1000,
        dst_port=2000,
        tcp_seq=1,
        tcp_ack=None,
        tcp_flags=None,
        payload_length=0,
        ip_id=None,
    )


def test_direction_statistics_separate_directions() -> None:
    a1 = packet(
        1,
        1.000,
        "10.0.0.1",
        "10.0.0.2",
    )

    b1 = packet(
        2,
        1.050,
        "10.0.0.1",
        "10.0.0.2",
    )

    reverse = packet(
        3,
        1.100,
        "10.0.0.2",
        "10.0.0.1",
    )

    matched = [
        MatchedPacket(
            fingerprint=fingerprint(),
            packet_a=a1,
            packet_b=b1,
            transit_time_seconds=0.050,
        )
    ]

    results = build_direction_statistics(
        matched,
        [],
        [reverse],
    )

    assert len(results) == 2

    forward = next(
        item
        for item in results
        if item.direction.src_ip == "10.0.0.1"
    )

    assert forward.matched == 1
    assert forward.median_delta_ms == 50.0
