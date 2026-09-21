from wirebond.analysis.boundaries import classify_boundaries
from wirebond.models import PacketRecord


def packet(
    frame: int,
    timestamp: float,
) -> PacketRecord:
    return PacketRecord(
        frame_number=frame,
        timestamp=timestamp,
        capture_id="test",
        protocol="TCP",
    )


def test_boundary_classification() -> None:
    packets = [
        packet(1, 100.050),
        packet(2, 105.000),
        packet(3, 109.900),
    ]

    result = classify_boundaries(
        packets,
        capture_start=100.000,
        capture_end=110.000,
    )

    assert result.total == 3
    assert result.near_start == 1
    assert result.near_end == 1
    assert result.interior == 1
