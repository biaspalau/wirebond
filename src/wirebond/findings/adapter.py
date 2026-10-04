"""Adapters between WireBond analysis snapshots and finding-rule inputs."""

from __future__ import annotations

from wirebond.findings.context import (
    DirectionFindingContext,
    FindingContext,
)
from wirebond.findings.snapshot import (
    ComparisonAnalysisSnapshot,
)


def finding_context_from_snapshot(
    snapshot: ComparisonAnalysisSnapshot,
) -> FindingContext:
    """Convert deterministic analysis measurements into finding inputs.

    This function intentionally performs no diagnosis.

    Its only responsibility is translating the normalized packet-analysis
    measurements into the structure consumed by the findings engine.

    Keeping this conversion separate makes the findings rules easier to
    test because they do not need real PCAP files or TShark.
    """

    directions = tuple(
        DirectionFindingContext(
            src_ip=direction.src_ip,
            dst_ip=direction.dst_ip,
            matched_packets=direction.matched,
            only_a=direction.only_a,
            only_b=direction.only_b,
            median_delta_ms=direction.median_delta_ms,
        )
        for direction in snapshot.directions
    )

    return FindingContext(
        exact_matched=snapshot.exact_matched,
        exact_only_a=snapshot.exact_only_a,
        exact_only_b=snapshot.exact_only_b,
        unresolved_a=snapshot.unresolved_a,
        unresolved_b=snapshot.unresolved_b,
        interior_unresolved_a=snapshot.interior_unresolved_a,
        interior_unresolved_b=snapshot.interior_unresolved_b,
        boundary_unresolved_a=snapshot.boundary_unresolved_a,
        boundary_unresolved_b=snapshot.boundary_unresolved_b,
        median_delta_ms=snapshot.median_delta_ms,
        stddev_delta_ms=snapshot.stddev_delta_ms,
        p95_delta_ms=snapshot.p95_delta_ms,
        iqr_delta_ms=snapshot.iqr_delta_ms,
        reordered_packets=snapshot.reordered_packets,
        reordering_inversions=snapshot.reordering_inversions,
        directions=directions,
    )
