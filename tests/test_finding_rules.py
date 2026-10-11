from wirebond.findings.context import (
    DirectionFindingContext,
    FindingContext,
)
from wirebond.findings.models import FindingCategory
from wirebond.findings.rules import generate_findings


def base_context(**overrides: object) -> FindingContext:
    values = {
        "exact_matched": 1000,
        "exact_only_a": 0,
        "exact_only_b": 0,
        "unresolved_a": 0,
        "unresolved_b": 0,
        "interior_unresolved_a": 0,
        "interior_unresolved_b": 0,
        "boundary_unresolved_a": 0,
        "boundary_unresolved_b": 0,
        "median_delta_ms": 0.01,
        "stddev_delta_ms": 0.01,
        "p95_delta_ms": 0.02,
        "iqr_delta_ms": 0.01,
        "reordered_packets": 0,
        "reordering_inversions": 0,
        "payload_reordering_matched": 0,
        "payload_reordered_packets": 0,
        "payload_reordering_inversions": 0,
        "control_reordering_inversions": 0,
        "directions": (),
    }

    values.update(overrides)

    return FindingContext(**values)


def test_delay_generates_latency_finding() -> None:
    findings = generate_findings(
        base_context(
            median_delta_ms=100.1,
            p95_delta_ms=101.0,
        )
    )

    assert findings[0].category == FindingCategory.LATENCY


def test_loss_generates_packet_disappearance() -> None:
    findings = generate_findings(
        base_context(
            unresolved_a=27,
            interior_unresolved_a=27,
        )
    )

    assert (
        findings[0].category
        == FindingCategory.PACKET_DISAPPEARANCE
    )


def test_duplicate_generates_duplication() -> None:
    findings = generate_findings(
        base_context(
            unresolved_b=33,
            interior_unresolved_b=33,
        )
    )

    assert findings[0].category == FindingCategory.DUPLICATION


def test_reordering_generates_reordering() -> None:
    findings = generate_findings(
        base_context(
            reordered_packets=20,
            reordering_inversions=12,
            payload_reordering_matched=1000,
            payload_reordered_packets=20,
            payload_reordering_inversions=12,
        )
    )

    assert findings[0].category == FindingCategory.REORDERING


def test_no_signal_returns_insufficient_evidence() -> None:
    findings = generate_findings(
        base_context()
    )

    assert (
        findings[0].category
        == FindingCategory.INSUFFICIENT_EVIDENCE
    )


def test_boundary_only_evidence_returns_insufficient_evidence() -> None:
    findings = generate_findings(
        base_context(
            unresolved_a=10,
            interior_unresolved_a=0,
            boundary_unresolved_a=10,
        )
    )

    assert (
        findings[0].category
        == FindingCategory.INSUFFICIENT_EVIDENCE
    )


def test_small_relative_timing_variation_is_not_latency() -> None:
    """Tiny timing values must not create a latency finding."""

    findings = generate_findings(
        base_context(
            median_delta_ms=0.01,
            p95_delta_ms=0.02,
            stddev_delta_ms=0.005,
            iqr_delta_ms=0.01,
        )
    )

    assert (
        findings[0].category
        == FindingCategory.INSUFFICIENT_EVIDENCE
    )


def test_loss_jitter_small_reverse_residual_keeps_strong_disappearance() -> None:
    """A tiny B-side residual should not erase strong A-side evidence."""

    findings = generate_findings(
        base_context(
            unresolved_a=77,
            unresolved_b=1,
            interior_unresolved_a=75,
            interior_unresolved_b=0,
            boundary_unresolved_a=2,
            boundary_unresolved_b=1,
            median_delta_ms=0.01,
            p95_delta_ms=0.02,
        )
    )

    disappearance = next(
        finding
        for finding in findings
        if (
            finding.category
            == FindingCategory.PACKET_DISAPPEARANCE
        )
    )

    assert disappearance.score == 5


def test_small_boundary_fraction_does_not_penalize_loss() -> None:
    """A small boundary minority should not materially weaken loss."""

    findings = generate_findings(
        base_context(
            unresolved_a=100,
            unresolved_b=0,
            interior_unresolved_a=92,
            boundary_unresolved_a=8,
        )
    )

    disappearance = next(
        finding
        for finding in findings
        if (
            finding.category
            == FindingCategory.PACKET_DISAPPEARANCE
        )
    )

    assert disappearance.score == 5
    assert not disappearance.weakening_evidence


def test_boundary_dominant_unresolved_does_not_create_loss_finding() -> None:
    """Capture-boundary-only evidence should remain insufficient."""

    findings = generate_findings(
        base_context(
            unresolved_a=10,
            unresolved_b=0,
            interior_unresolved_a=0,
            boundary_unresolved_a=10,
        )
    )

    assert all(
        finding.category
        != FindingCategory.PACKET_DISAPPEARANCE
        for finding in findings
    )


def test_material_boundary_fraction_weakens_disappearance() -> None:
    """A substantial boundary fraction should reduce evidence strength."""

    findings = generate_findings(
        base_context(
            unresolved_a=10,
            unresolved_b=0,
            interior_unresolved_a=7,
            boundary_unresolved_a=3,
        )
    )

    disappearance = next(
        finding
        for finding in findings
        if (
            finding.category
            == FindingCategory.PACKET_DISAPPEARANCE
        )
    )

    assert disappearance.weakening_evidence


def test_directional_latency_detects_hidden_global_median() -> None:
    """Directional timing should detect impairment hidden by global mixing."""

    findings = generate_findings(
        base_context(
            exact_matched=1722,
            median_delta_ms=0.002,
            p95_delta_ms=72.584,
            directions=(
                DirectionFindingContext(
                    src_ip="10.10.1.2",
                    dst_ip="10.10.2.2",
                    matched_packets=871,
                    only_a=122,
                    only_b=301,
                    median_delta_ms=60.466,
                ),
                DirectionFindingContext(
                    src_ip="10.10.2.2",
                    dst_ip="10.10.1.2",
                    matched_packets=851,
                    only_a=0,
                    only_b=0,
                    median_delta_ms=-0.017,
                ),
            ),
        )
    )

    latency = next(
        finding
        for finding in findings
        if finding.category == FindingCategory.LATENCY
    )

    assert latency.score >= 2


def test_normal_directional_timing_does_not_create_latency() -> None:
    """Sub-millisecond directional timing should remain normal."""

    findings = generate_findings(
        base_context(
            exact_matched=1036,
            median_delta_ms=0.003,
            p95_delta_ms=0.091,
            directions=(
                DirectionFindingContext(
                    src_ip="10.10.1.2",
                    dst_ip="10.10.2.2",
                    matched_packets=649,
                    only_a=0,
                    only_b=0,
                    median_delta_ms=0.013,
                ),
                DirectionFindingContext(
                    src_ip="10.10.2.2",
                    dst_ip="10.10.1.2",
                    matched_packets=387,
                    only_a=0,
                    only_b=1,
                    median_delta_ms=-0.014,
                ),
            ),
        )
    )

    assert all(
        finding.category != FindingCategory.LATENCY
        for finding in findings
    )


def test_negative_directional_delta_uses_magnitude() -> None:
    """Reverse-direction observation order can produce a negative delta."""

    findings = generate_findings(
        base_context(
            exact_matched=100,
            median_delta_ms=0.0,
            p95_delta_ms=0.1,
            directions=(
                DirectionFindingContext(
                    src_ip="10.10.2.2",
                    dst_ip="10.10.1.2",
                    matched_packets=100,
                    only_a=0,
                    only_b=0,
                    median_delta_ms=-50.0,
                ),
            ),
        )
    )

    assert any(
        finding.category == FindingCategory.LATENCY
        for finding in findings
    )


def test_tiny_directional_sample_does_not_establish_latency() -> None:
    """A few timing samples should not create a directional finding."""

    findings = generate_findings(
        base_context(
            exact_matched=5,
            median_delta_ms=0.01,
            p95_delta_ms=0.02,
            directions=(
                DirectionFindingContext(
                    src_ip="10.10.1.2",
                    dst_ip="10.10.2.2",
                    matched_packets=3,
                    only_a=0,
                    only_b=0,
                    median_delta_ms=200.0,
                ),
            ),
        )
    )

    assert all(
        finding.category != FindingCategory.LATENCY
        for finding in findings
    )


def test_ack_only_order_changes_do_not_create_reordering() -> None:
    """ACK/control ordering changes alone are insufficient."""

    findings = generate_findings(
        base_context(
            reordered_packets=7,
            reordering_inversions=4,
            payload_reordering_matched=4902,
            payload_reordered_packets=0,
            payload_reordering_inversions=0,
            control_reordering_inversions=4,
        )
    )

    assert all(
        finding.category != FindingCategory.REORDERING
        for finding in findings
    )


def test_tiny_payload_order_change_does_not_create_reordering() -> None:
    """One isolated payload inversion should remain insufficient."""

    findings = generate_findings(
        base_context(
            reordered_packets=12,
            reordering_inversions=8,
            payload_reordering_matched=2051,
            payload_reordered_packets=2,
            payload_reordering_inversions=1,
            control_reordering_inversions=7,
        )
    )

    assert all(
        finding.category != FindingCategory.REORDERING
        for finding in findings
    )


def test_payload_reordering_creates_finding() -> None:
    """Controlled reorder scenario contains payload-bearing evidence."""

    findings = generate_findings(
        base_context(
            reordered_packets=9,
            reordering_inversions=7,
            payload_reordering_matched=1094,
            payload_reordered_packets=9,
            payload_reordering_inversions=7,
            control_reordering_inversions=0,
        )
    )

    reorder = next(
        finding
        for finding in findings
        if finding.category == FindingCategory.REORDERING
    )

    assert reorder.score == 3


def test_weak_but_repeated_payload_reordering_is_preserved() -> None:
    """Reorder+loss retains enough payload evidence to remain detectable."""

    findings = generate_findings(
        base_context(
            reordered_packets=11,
            reordering_inversions=8,
            payload_reordering_matched=2962,
            payload_reordered_packets=4,
            payload_reordering_inversions=2,
            control_reordering_inversions=6,
        )
    )

    assert any(
        finding.category == FindingCategory.REORDERING
        for finding in findings
    )


def test_large_jitter_induced_payload_reordering_is_observable() -> None:
    """Large payload order changes remain a valid observable finding."""

    findings = generate_findings(
        base_context(
            reordered_packets=775,
            reordering_inversions=726,
            payload_reordering_matched=1233,
            payload_reordered_packets=740,
            payload_reordering_inversions=702,
            control_reordering_inversions=17,
        )
    )

    reorder = next(
        finding
        for finding in findings
        if finding.category == FindingCategory.REORDERING
    )

    assert reorder.score == 4
