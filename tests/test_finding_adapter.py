from wirebond.findings.adapter import finding_context_from_snapshot
from wirebond.findings.snapshot import (
    ComparisonAnalysisSnapshot,
    DirectionSnapshot,
)


def test_snapshot_converts_to_finding_context() -> None:
    """Verify deterministic measurements survive adapter conversion."""

    snapshot = ComparisonAnalysisSnapshot(
        capture_a="capture_a.pcap",
        capture_b="capture_b.pcap",
        target_ip="10.10.2.2",
        exact_matched=2330,
        exact_only_a=27,
        exact_only_b=0,
        eligible_a=2357,
        eligible_b=2330,
        unresolved_a=27,
        unresolved_b=0,
        reconciled_a=0,
        reconciled_b=0,
        interior_unresolved_a=27,
        interior_unresolved_b=0,
        boundary_unresolved_a=0,
        boundary_unresolved_b=0,
        median_delta_ms=0.006,
        mean_delta_ms=0.008,
        stddev_delta_ms=0.004,
        p25_delta_ms=0.004,
        p75_delta_ms=0.009,
        p95_delta_ms=0.015,
        iqr_delta_ms=0.005,
        min_delta_ms=0.001,
        max_delta_ms=0.030,
        reordered_packets=9,
        reordering_inversions=7,
        payload_reordering_matched=1094,
        payload_reordered_packets=9,
        payload_reordering_inversions=7,
        control_reordering_inversions=0,
        directions=(
            DirectionSnapshot(
                src_ip="10.10.1.2",
                dst_ip="10.10.2.2",
                matched=1200,
                only_a=27,
                only_b=0,
                median_delta_ms=0.006,
            ),
        ),
    )

    context = finding_context_from_snapshot(snapshot)

    assert context.exact_matched == 2330
    assert context.exact_only_a == 27
    assert context.exact_only_b == 0

    assert context.unresolved_a == 27
    assert context.unresolved_b == 0

    assert context.interior_unresolved_a == 27
    assert context.boundary_unresolved_a == 0

    assert context.median_delta_ms == 0.006
    assert context.stddev_delta_ms == 0.004
    assert context.p95_delta_ms == 0.015
    assert context.iqr_delta_ms == 0.005

    assert context.reordered_packets == 9
    assert context.reordering_inversions == 7

    assert context.payload_reordering_matched == 1094
    assert context.payload_reordered_packets == 9
    assert context.payload_reordering_inversions == 7
    assert context.control_reordering_inversions == 0

    assert len(context.directions) == 1

    direction = context.directions[0]

    assert direction.src_ip == "10.10.1.2"
    assert direction.dst_ip == "10.10.2.2"
    assert direction.matched_packets == 1200
    assert direction.only_a == 27
    assert direction.only_b == 0
    assert direction.median_delta_ms == 0.006
