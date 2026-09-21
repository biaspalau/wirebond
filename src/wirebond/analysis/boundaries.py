"""Capture-boundary classification for unmatched observations."""

from __future__ import annotations

from dataclasses import dataclass

from wirebond.models import PacketRecord


@dataclass(frozen=True)
class BoundaryConfig:
    """Configuration for capture-boundary classification."""

    window_seconds: float = 0.250


@dataclass(frozen=True)
class BoundaryClassification:
    """Classification of unmatched packets relative to capture boundaries."""

    total: int
    near_start: int
    near_end: int
    interior: int

    @property
    def boundary_total(self) -> int:
        return self.near_start + self.near_end


def classify_boundaries(
    packets: list[PacketRecord],
    *,
    capture_start: float | None,
    capture_end: float | None,
    config: BoundaryConfig | None = None,
) -> BoundaryClassification:
    """Classify packets as start-boundary, end-boundary, or interior."""

    boundary_config = config or BoundaryConfig()

    near_start = 0
    near_end = 0
    interior = 0

    for packet in packets:
        is_start = False
        is_end = False

        if capture_start is not None:
            is_start = (
                packet.timestamp - capture_start
                <= boundary_config.window_seconds
            )

        if capture_end is not None:
            is_end = (
                capture_end - packet.timestamp
                <= boundary_config.window_seconds
            )

        if is_start:
            near_start += 1
        elif is_end:
            near_end += 1
        else:
            interior += 1

    return BoundaryClassification(
        total=len(packets),
        near_start=near_start,
        near_end=near_end,
        interior=interior,
    )
