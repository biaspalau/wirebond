"""Directional packet and correlation statistics."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from statistics import median

from wirebond.models import MatchedPacket, PacketRecord


@dataclass(frozen=True, order=True)
class DirectionKey:
    """Directional IP endpoint pair."""

    src_ip: str
    dst_ip: str

    def __str__(self) -> str:
        return f"{self.src_ip} -> {self.dst_ip}"


@dataclass(frozen=True)
class DirectionStatistics:
    """Statistics for one packet direction."""

    direction: DirectionKey
    matched: int
    only_a: int
    only_b: int
    median_delta_ms: float | None


def packet_direction(packet: PacketRecord) -> DirectionKey | None:
    """Return packet direction when both IP endpoints are available."""
    if packet.src_ip is None or packet.dst_ip is None:
        return None

    return DirectionKey(
        src_ip=packet.src_ip,
        dst_ip=packet.dst_ip,
    )


def build_direction_statistics(
    matched: list[MatchedPacket],
    only_a: list[PacketRecord],
    only_b: list[PacketRecord],
) -> list[DirectionStatistics]:
    """Build directional statistics from comparison results."""

    matched_counts: dict[DirectionKey, int] = defaultdict(int)
    only_a_counts: dict[DirectionKey, int] = defaultdict(int)
    only_b_counts: dict[DirectionKey, int] = defaultdict(int)
    deltas: dict[DirectionKey, list[float]] = defaultdict(list)

    directions: set[DirectionKey] = set()

    for match in matched:
        if match.packet_a is None or match.packet_b is None:
            continue

        direction = packet_direction(match.packet_a)

        if direction is None:
            continue

        directions.add(direction)
        matched_counts[direction] += 1

        if match.transit_time_seconds is not None:
            deltas[direction].append(
                match.transit_time_seconds * 1000
            )

    for packet in only_a:
        direction = packet_direction(packet)

        if direction is None:
            continue

        directions.add(direction)
        only_a_counts[direction] += 1

    for packet in only_b:
        direction = packet_direction(packet)

        if direction is None:
            continue

        directions.add(direction)
        only_b_counts[direction] += 1

    results: list[DirectionStatistics] = []

    for direction in sorted(directions):
        direction_deltas = deltas.get(direction, [])

        results.append(
            DirectionStatistics(
                direction=direction,
                matched=matched_counts.get(direction, 0),
                only_a=only_a_counts.get(direction, 0),
                only_b=only_b_counts.get(direction, 0),
                median_delta_ms=(
                    median(direction_deltas)
                    if direction_deltas
                    else None
                ),
            )
        )

    return results
