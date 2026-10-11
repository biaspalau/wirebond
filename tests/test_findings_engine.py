from wirebond.findings.engine import analyze_snapshot
from wirebond.findings.models import FindingCategory
from wirebond.findings.snapshot import ComparisonAnalysisSnapshot


def test_loss_snapshot_generates_loss_finding() -> None:
    snapshot = ComparisonAnalysisSnapshot(
        capture_a="loss_A.pcap",
        capture_b="loss_B.pcap",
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
        mean_delta_ms=0.006,
        stddev_delta_ms=0.003,
        p25_delta_ms=0.004,
        p75_delta_ms=0.008,
        p95_delta_ms=0.012,
        iqr_delta_ms=0.004,
        min_delta_ms=0.001,
        max_delta_ms=0.020,
        reordered_packets=0,
        reordering_inversions=0,
        payload_reordering_matched=0,
        payload_reordered_packets=0,
        payload_reordering_inversions=0,
        control_reordering_inversions=0,
    )

    report = analyze_snapshot(snapshot)

    assert report.findings
    assert (
        report.findings[0].category
        == FindingCategory.PACKET_DISAPPEARANCE
    )


def test_healthy_snapshot_returns_insufficient_evidence() -> None:
    snapshot = ComparisonAnalysisSnapshot(
        capture_a="normal_A.pcap",
        capture_b="normal_B.pcap",
        target_ip="10.10.2.2",
        exact_matched=1000,
        exact_only_a=0,
        exact_only_b=0,
        eligible_a=1000,
        eligible_b=1000,
        unresolved_a=0,
        unresolved_b=0,
        reconciled_a=0,
        reconciled_b=0,
        interior_unresolved_a=0,
        interior_unresolved_b=0,
        boundary_unresolved_a=0,
        boundary_unresolved_b=0,
        median_delta_ms=0.005,
        mean_delta_ms=0.006,
        stddev_delta_ms=0.002,
        p25_delta_ms=0.004,
        p75_delta_ms=0.007,
        p95_delta_ms=0.010,
        iqr_delta_ms=0.003,
        min_delta_ms=0.001,
        max_delta_ms=0.020,
        reordered_packets=0,
        reordering_inversions=0,
        payload_reordering_matched=0,
        payload_reordered_packets=0,
        payload_reordering_inversions=0,
        control_reordering_inversions=0,
    )

    report = analyze_snapshot(snapshot)

    assert len(report.findings) == 1
    assert (
        report.findings[0].category
        == FindingCategory.INSUFFICIENT_EVIDENCE
    )
