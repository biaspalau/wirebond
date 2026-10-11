"""Input context for deterministic WireBond finding rules."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DirectionFindingContext:
    """Metrics for one IP direction."""

    src_ip: str
    dst_ip: str

    matched_packets: int
    only_a: int
    only_b: int

    median_delta_ms: float | None


@dataclass(frozen=True)
class FindingContext:
    """Normalized analysis metrics consumed by the finding engine."""

    exact_matched: int

    exact_only_a: int
    exact_only_b: int

    unresolved_a: int
    unresolved_b: int

    interior_unresolved_a: int
    interior_unresolved_b: int

    boundary_unresolved_a: int
    boundary_unresolved_b: int

    median_delta_ms: float | None
    stddev_delta_ms: float | None
    p95_delta_ms: float | None
    iqr_delta_ms: float | None

    reordered_packets: int
    reordering_inversions: int

    # Stronger data-path ordering evidence calculated only from
    # payload-bearing matched TCP packets.
    payload_reordering_matched: int
    payload_reordered_packets: int
    payload_reordering_inversions: int

    # Retained as diagnostic context. ACK/control ordering changes can
    # occur as a secondary TCP effect and should not independently
    # establish packet reordering.
    control_reordering_inversions: int

    directions: tuple[DirectionFindingContext, ...] = ()
