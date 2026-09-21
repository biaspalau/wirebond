"""Cross-capture TCP reordering analysis."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from wirebond.models import MatchedPacket


@dataclass(frozen=True, order=True)
class FlowDirectionKey:
    """One directional TCP 4-tuple."""

    src_ip: str
    src_port: int
    dst_ip: str
    dst_port: int


@dataclass(frozen=True)
class FlowReorderingResult:
    """Reordering measurements for one directional TCP flow."""

    flow: FlowDirectionKey

    matched_packets: int

    packets_with_rank_change: int

    inversion_count: int

    @property
    def rank_change_rate(self) -> float:
        if self.matched_packets == 0:
            return 0.0

        return (
            self.packets_with_rank_change
            / self.matched_packets
        )


@dataclass(frozen=True)
class ReorderingSummary:
    """Aggregate cross-capture reordering results."""

    flows_analyzed: int

    matched_packets: int

    packets_with_rank_change: int

    inversion_count: int

    flow_results: tuple[FlowReorderingResult, ...]

    @property
    def rank_change_rate(self) -> float:
        if self.matched_packets == 0:
            return 0.0

        return (
            self.packets_with_rank_change
            / self.matched_packets
        )


def _flow_key(
    match: MatchedPacket,
) -> FlowDirectionKey | None:
    """Construct directional TCP flow identity from packet A."""

    packet = match.packet_a

    if packet is None:
        return None

    if packet.protocol != "TCP":
        return None

    if (
        packet.src_ip is None
        or packet.dst_ip is None
        or packet.src_port is None
        or packet.dst_port is None
    ):
        return None

    return FlowDirectionKey(
        src_ip=packet.src_ip,
        src_port=packet.src_port,
        dst_ip=packet.dst_ip,
        dst_port=packet.dst_port,
    )


def _count_inversions(values: list[int]) -> int:
    """Count order inversions using merge sort."""

    def merge_count(sequence: list[int]) -> tuple[list[int], int]:
        if len(sequence) <= 1:
            return sequence, 0

        midpoint = len(sequence) // 2

        left, left_count = merge_count(
            sequence[:midpoint]
        )

        right, right_count = merge_count(
            sequence[midpoint:]
        )

        merged: list[int] = []

        i = 0
        j = 0
        split_count = 0

        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1

                split_count += len(left) - i

        merged.extend(left[i:])
        merged.extend(right[j:])

        return (
            merged,
            left_count
            + right_count
            + split_count,
        )

    _, inversion_count = merge_count(values)

    return inversion_count


def detect_reordering(
    matched_packets: list[MatchedPacket],
) -> ReorderingSummary:
    """Detect order changes per directional TCP flow."""

    groups: dict[
        FlowDirectionKey,
        list[MatchedPacket],
    ] = defaultdict(list)

    for match in matched_packets:
        if match.packet_a is None or match.packet_b is None:
            continue

        flow = _flow_key(match)

        if flow is None:
            continue

        groups[flow].append(match)

    flow_results: list[FlowReorderingResult] = []

    total_matched = 0
    total_rank_changed = 0
    total_inversions = 0

    for flow, matches in sorted(groups.items()):
        if len(matches) < 2:
            continue

        # Establish canonical ordering from Capture A.
        ordered_a = sorted(
            matches,
            key=lambda match: (
                match.packet_a.frame_number
                if match.packet_a
                else -1
            ),
        )

        # Determine Capture B ordering.
        ordered_b = sorted(
            matches,
            key=lambda match: (
                match.packet_b.frame_number
                if match.packet_b
                else -1
            ),
        )

        b_rank: dict[int, int] = {}

        for rank, match in enumerate(ordered_b):
            b_rank[id(match)] = rank

        b_rank_sequence = [
            b_rank[id(match)]
            for match in ordered_a
        ]

        packets_with_rank_change = sum(
            1
            for expected_rank, actual_rank
            in enumerate(b_rank_sequence)
            if expected_rank != actual_rank
        )

        inversion_count = _count_inversions(
            b_rank_sequence
        )

        flow_result = FlowReorderingResult(
            flow=flow,
            matched_packets=len(matches),
            packets_with_rank_change=(
                packets_with_rank_change
            ),
            inversion_count=inversion_count,
        )

        flow_results.append(flow_result)

        total_matched += len(matches)

        total_rank_changed += (
            packets_with_rank_change
        )

        total_inversions += inversion_count

    return ReorderingSummary(
        flows_analyzed=len(flow_results),
        matched_packets=total_matched,
        packets_with_rank_change=(
            total_rank_changed
        ),
        inversion_count=total_inversions,
        flow_results=tuple(flow_results),
    )
