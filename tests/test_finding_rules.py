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


def test_boundary_evidence_weakens_loss() -> None:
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
    """Tiny timing values must not create a latency finding.

    A large percentage increase between very small values is not
    sufficient evidence of meaningful path latency.
    """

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

    assert not (
        disappearance.weakening_evidence
    )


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

    assert (
        disappearance.weakening_evidence
    )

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
