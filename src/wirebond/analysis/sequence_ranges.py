"""TCP sequence-range reconciliation.

This module provides a second-stage correlation layer for cases where
network-stack segmentation or coalescing changes packet boundaries between
capture points.

Exact packet fingerprinting remains the primary matching mechanism.

Sequence-range reconciliation is intentionally conservative and operates
only on unmatched payload-bearing TCP observations.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from statistics import median

from wirebond.models import MatchedPacket, PacketRecord


@dataclass(frozen=True, order=True)
class TcpFlowDirection:
    """Directional TCP flow identity."""

    src_ip: str
    src_port: int
    dst_ip: str
    dst_port: int


@dataclass(frozen=True)
class SequenceRange:
    """TCP byte interval represented as [start, end)."""

    start: int
    end: int

    @property
    def length(self) -> int:
        return max(0, self.end - self.start)


@dataclass(frozen=True)
class RangeReconciliationConfig:
    """Configuration for segmentation-aware reconciliation."""

    # Candidate observations must occur near the expected downstream
    # timestamp. This prevents a much later retransmission from being used
    # to explain an earlier missing packet.
    max_time_deviation_seconds: float = 1.0

    # Require complete TCP byte-range coverage before considering an
    # unmatched observation reconciled.
    coverage_fraction_required: float = 1.0


@dataclass(frozen=True)
class RangeReconciliationResult:
    """Result of segmentation-aware reconciliation."""

    reconciled_a: tuple[PacketRecord, ...]
    reconciled_b: tuple[PacketRecord, ...]

    unresolved_a: tuple[PacketRecord, ...]
    unresolved_b: tuple[PacketRecord, ...]

    @property
    def reconciled_a_count(self) -> int:
        return len(self.reconciled_a)

    @property
    def reconciled_b_count(self) -> int:
        return len(self.reconciled_b)

    @property
    def unresolved_a_count(self) -> int:
        return len(self.unresolved_a)

    @property
    def unresolved_b_count(self) -> int:
        return len(self.unresolved_b)


def _flow(packet: PacketRecord) -> TcpFlowDirection | None:
    """Return directional TCP flow identity."""

    if packet.protocol != "TCP":
        return None

    if (
        packet.src_ip is None
        or packet.dst_ip is None
        or packet.src_port is None
        or packet.dst_port is None
    ):
        return None

    return TcpFlowDirection(
        src_ip=packet.src_ip,
        src_port=packet.src_port,
        dst_ip=packet.dst_ip,
        dst_port=packet.dst_port,
    )


def _range(packet: PacketRecord) -> SequenceRange | None:
    """Return payload sequence range for one packet."""

    if packet.tcp_seq is None:
        return None

    payload_length = packet.payload_length or 0

    if payload_length <= 0:
        return None

    return SequenceRange(
        start=packet.tcp_seq,
        end=packet.tcp_seq + payload_length,
    )


def _is_retransmission(packet: PacketRecord) -> bool:
    """Return whether TShark marked the observation as retransmitted."""

    return bool(
        packet.attributes.get("tcp.analysis.retransmission")
        or packet.attributes.get(
            "tcp.analysis.fast_retransmission"
        )
    )


def _overlap(
    first: SequenceRange,
    second: SequenceRange,
) -> SequenceRange | None:
    """Return the intersection of two ranges."""

    start = max(first.start, second.start)
    end = min(first.end, second.end)

    if end <= start:
        return None

    return SequenceRange(
        start=start,
        end=end,
    )


def _merged_length(
    intervals: list[SequenceRange],
) -> int:
    """Return unique byte coverage across intervals."""

    if not intervals:
        return 0

    ordered = sorted(
        intervals,
        key=lambda interval: (
            interval.start,
            interval.end,
        ),
    )

    total = 0

    current_start = ordered[0].start
    current_end = ordered[0].end

    for interval in ordered[1:]:
        if interval.start <= current_end:
            current_end = max(
                current_end,
                interval.end,
            )
        else:
            total += current_end - current_start

            current_start = interval.start
            current_end = interval.end

    total += current_end - current_start

    return total


def _direction_offsets(
    matched: list[MatchedPacket],
) -> dict[TcpFlowDirection, float]:
    """Estimate per-flow directional timestamp offset from exact matches."""

    values: dict[
        TcpFlowDirection,
        list[float],
    ] = defaultdict(list)

    for match in matched:
        if (
            match.packet_a is None
            or match.packet_b is None
            or match.transit_time_seconds is None
        ):
            continue

        flow = _flow(match.packet_a)

        if flow is None:
            continue

        values[flow].append(
            match.transit_time_seconds
        )

    offsets: dict[
        TcpFlowDirection,
        float,
    ] = {}

    for flow, samples in values.items():
        if samples:
            offsets[flow] = median(samples)

    return offsets


def _fully_covered(
    packet: PacketRecord,
    candidates: list[PacketRecord],
    *,
    expected_timestamp: float,
    config: RangeReconciliationConfig,
) -> bool:
    """Return whether candidate packets cover the full TCP byte range."""

    packet_range = _range(packet)

    if packet_range is None:
        return False

    coverage_intervals: list[SequenceRange] = []

    for candidate in candidates:
        candidate_range = _range(candidate)

        if candidate_range is None:
            continue

        # Avoid using a clearly later retransmission to reconcile an
        # earlier segmentation mismatch.
        if _is_retransmission(candidate):
            continue

        time_difference = abs(
            candidate.timestamp
            - expected_timestamp
        )

        if (
            time_difference
            > config.max_time_deviation_seconds
        ):
            continue

        intersection = _overlap(
            packet_range,
            candidate_range,
        )

        if intersection is not None:
            coverage_intervals.append(
                intersection
            )

    covered_bytes = _merged_length(
        coverage_intervals
    )

    if packet_range.length == 0:
        return False

    coverage_fraction = (
        covered_bytes
        / packet_range.length
    )

    return (
        coverage_fraction
        >= config.coverage_fraction_required
    )


def reconcile_sequence_ranges(
    *,
    matched: list[MatchedPacket],
    only_a: list[PacketRecord],
    only_b: list[PacketRecord],
    config: RangeReconciliationConfig | None = None,
) -> RangeReconciliationResult:
    """Reconcile segmentation differences among exact unmatched packets."""

    range_config = (
        config
        or RangeReconciliationConfig()
    )

    offsets = _direction_offsets(
        matched
    )

    groups_a: dict[
        TcpFlowDirection,
        list[PacketRecord],
    ] = defaultdict(list)

    groups_b: dict[
        TcpFlowDirection,
        list[PacketRecord],
    ] = defaultdict(list)

    # ------------------------------------------------------------
    # Candidate packet pools
    # ------------------------------------------------------------
    #
    # Sequence-range reconciliation is performed after exact packet
    # matching.
    #
    # Originally, candidate coverage was limited to only_a and only_b.
    # That is too restrictive when packet boundaries differ between
    # observation points.
    #
    # Example:
    #
    #     Capture A:
    #         one 7240-byte TCP observation
    #
    #     Capture B:
    #         several smaller TCP observations
    #
    # Some of those B observations may already have been consumed by
    # exact matching with other A observations. Their TCP bytes still
    # provide valid evidence that the larger A-side byte range reached
    # capture B.
    #
    # Therefore candidate pools contain:
    #
    #     unmatched observations
    #     +
    #     exact-matched observations
    #
    # Existing time, flow, retransmission, and complete-coverage checks
    # remain in force.

    for packet in only_a:
        flow = _flow(
            packet
        )

        if flow is not None:
            groups_a[
                flow
            ].append(
                packet
            )

    for packet in only_b:
        flow = _flow(
            packet
        )

        if flow is not None:
            groups_b[
                flow
            ].append(
                packet
            )

    for match in matched:
        packet_a = (
            match.packet_a
        )

        packet_b = (
            match.packet_b
        )

        if packet_a is not None:
            flow_a = _flow(
                packet_a
            )

            if flow_a is not None:
                groups_a[
                    flow_a
                ].append(
                    packet_a
                )

        if packet_b is not None:
            flow_b = _flow(
                packet_b
            )

            if flow_b is not None:
                groups_b[
                    flow_b
                ].append(
                    packet_b
                )

    reconciled_a: list[PacketRecord] = []
    reconciled_b: list[PacketRecord] = []

    unresolved_a: list[PacketRecord] = []
    unresolved_b: list[PacketRecord] = []

    # ------------------------------------------------------------
    # A -> B range reconciliation
    # ------------------------------------------------------------

    for packet in only_a:
        flow = _flow(packet)

        if flow is None or _range(packet) is None:
            unresolved_a.append(packet)
            continue

        offset = offsets.get(flow, 0.0)

        expected_b_timestamp = (
            packet.timestamp + offset
        )

        candidates = groups_b.get(
            flow,
            [],
        )

        if _fully_covered(
            packet,
            candidates,
            expected_timestamp=expected_b_timestamp,
            config=range_config,
        ):
            reconciled_a.append(packet)
        else:
            unresolved_a.append(packet)

    # ------------------------------------------------------------
    # B -> A range reconciliation
    # ------------------------------------------------------------

    for packet in only_b:
        flow = _flow(packet)

        if flow is None or _range(packet) is None:
            unresolved_b.append(packet)
            continue

        offset = offsets.get(flow, 0.0)

        expected_a_timestamp = (
            packet.timestamp - offset
        )

        candidates = groups_a.get(
            flow,
            [],
        )

        if _fully_covered(
            packet,
            candidates,
            expected_timestamp=expected_a_timestamp,
            config=range_config,
        ):
            reconciled_b.append(packet)
        else:
            unresolved_b.append(packet)

    return RangeReconciliationResult(
        reconciled_a=tuple(reconciled_a),
        reconciled_b=tuple(reconciled_b),
        unresolved_a=tuple(unresolved_a),
        unresolved_b=tuple(unresolved_b),
    )
