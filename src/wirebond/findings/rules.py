"""Deterministic WireBond finding rules."""

from __future__ import annotations

from wirebond.findings.context import FindingContext
from wirebond.findings.models import (
    Evidence,
    EvidenceStrength,
    EvidenceType,
    Finding,
    FindingCategory,
)
from wirebond.findings.scoring import strength_from_score


def _latency_finding(
    context: FindingContext,
) -> Finding | None:
    """Evaluate evidence for elevated cross-capture timing.

    Timing-distribution spread is supporting evidence only after
    an elevated absolute timestamp delta has been established.

    This prevents tiny timing values such as a 0.01 ms median and
    0.02 ms P95 from producing a latency finding merely because
    the relative difference is large.
    """

    supporting: list[Evidence] = []
    weakening: list[Evidence] = []

    score = 0

    median_delta = context.median_delta_ms

    if median_delta is None:
        return None

    # ------------------------------------------------------------
    # Primary absolute timing evidence
    # ------------------------------------------------------------
    #
    # These thresholds are initial engineering values for the
    # controlled WireBond lab. They are hypotheses to be tested and
    # tuned against the evaluation dataset, not universal network
    # latency thresholds.

    if median_delta >= 100:
        supporting.append(
            Evidence(
                evidence_id="latency-median-high",
                evidence_type=EvidenceType.OBSERVATION,
                summary=(
                    "Median matched-packet timestamp delta "
                    f"is {median_delta:.3f} ms."
                ),
                weight=3,
                attributes={
                    "median_delta_ms": median_delta,
                },
            )
        )

        score += 3

    elif median_delta >= 20:
        supporting.append(
            Evidence(
                evidence_id="latency-median-elevated",
                evidence_type=EvidenceType.OBSERVATION,
                summary=(
                    "Median matched-packet timestamp delta "
                    f"is elevated at {median_delta:.3f} ms."
                ),
                weight=2,
                attributes={
                    "median_delta_ms": median_delta,
                },
            )
        )

        score += 2

    # ------------------------------------------------------------
    # Distribution-spread evidence
    # ------------------------------------------------------------
    #
    # Spread is allowed to strengthen an existing latency signal,
    # but it must not independently create a latency finding.
    #
    # This is especially important for very small timing values,
    # where a large percentage difference may have no practical
    # significance.

    if (
        score > 0
        and context.p95_delta_ms is not None
        and median_delta > 0
        and context.p95_delta_ms >= median_delta * 1.5
    ):
        supporting.append(
            Evidence(
                evidence_id="latency-tail-spread",
                evidence_type=EvidenceType.OBSERVATION,
                summary=(
                    "Upper timing distribution is substantially "
                    "above the median."
                ),
                weight=1,
                attributes={
                    "median_delta_ms": median_delta,
                    "p95_delta_ms": context.p95_delta_ms,
                },
            )
        )

        score += 1

    # ------------------------------------------------------------
    # Small-sample weakening evidence
    # ------------------------------------------------------------

    if score > 0 and context.exact_matched < 10:
        weakening.append(
            Evidence(
                evidence_id="latency-small-sample",
                evidence_type=EvidenceType.ARTIFACT_RISK,
                summary=(
                    "Too few exact packet matches are available "
                    "for strong timing inference."
                ),
                weight=-2,
                attributes={
                    "matched_packets": context.exact_matched,
                },
            )
        )

        score -= 2

    # No meaningful absolute latency evidence was found.
    if score <= 0:
        return None

    return Finding(
        category=FindingCategory.LATENCY,
        title="Elevated cross-capture timing",
        score=score,
        strength=strength_from_score(score),
        summary=(
            "Matched packet observations show an elevated "
            "cross-capture timestamp difference."
        ),
        supporting_evidence=tuple(supporting),
        weakening_evidence=tuple(weakening),
        alternative_explanations=(
            "Capture-clock offset if captures were recorded "
            "on independent systems.",
            "Queueing or rate shaping rather than fixed propagation delay.",
        ),
        recommended_checks=(
            "Review timing separately by traffic direction.",
            "Verify capture clocks are aligned.",
            "Inspect P95, IQR, and standard deviation for jitter.",
        ),
    )

def _packet_disappearance_finding(
    context: FindingContext,
) -> Finding | None:
    """Evaluate evidence for packet disappearance between capture points.

    This rule intentionally evaluates proportions rather than treating
    boundary observations as a binary condition.

    Example:

        75 interior unresolved observations
        2 boundary unresolved observations

    should provide stronger disappearance evidence than:

        2 interior unresolved observations
        8 boundary unresolved observations

    even though both cases technically contain boundary observations.

    The thresholds below are initial engineering hypotheses for the
    controlled WireBond dataset. They must be evaluated and tuned against
    measured scenario results rather than treated as universal constants.
    """

    supporting: list[Evidence] = []
    weakening: list[Evidence] = []

    score = 0

    total_a = context.unresolved_a

    # There cannot be an A-to-B disappearance finding if nothing remains
    # unresolved at Capture A after sequence-range reconciliation.
    if total_a <= 0:
        return None

    interior_a = (
        context.interior_unresolved_a
    )

    boundary_a = (
        context.boundary_unresolved_a
    )

    # ------------------------------------------------------------
    # Calculate proportions
    # ------------------------------------------------------------

    interior_ratio = (
        interior_a
        / total_a
    )

    boundary_ratio = (
        boundary_a
        / total_a
    )

    # ------------------------------------------------------------
    # 1. Interior unresolved observations
    # ------------------------------------------------------------
    #
    # Interior observations are stronger than boundary observations
    # because they are less likely to be explained by capture start/stop
    # timing differences.

    if interior_a > 0:
        supporting.append(
            Evidence(
                evidence_id=(
                    "loss-interior-a"
                ),
                evidence_type=(
                    EvidenceType.CORRELATION
                ),
                summary=(
                    f"{interior_a} upstream observations "
                    "remain unresolved downstream away "
                    "from capture boundaries."
                ),
                weight=2,
                attributes={
                    "interior_unresolved_a": (
                        interior_a
                    ),
                    "unresolved_a": (
                        total_a
                    ),
                    "interior_ratio": (
                        interior_ratio
                    ),
                },
            )
        )

        score += 2

    # ------------------------------------------------------------
    # 2. Multiple interior observations
    # ------------------------------------------------------------
    #
    # One isolated observation is weaker evidence than several
    # independent unresolved observations.
    #
    # The threshold of five observations is an initial evaluation
    # threshold and may be revised using the controlled dataset.

    if interior_a >= 5:
        supporting.append(
            Evidence(
                evidence_id=(
                    "loss-multiple-interior"
                ),
                evidence_type=(
                    EvidenceType.CORRELATION
                ),
                summary=(
                    "Multiple interior upstream observations "
                    "remain unresolved downstream."
                ),
                weight=1,
                attributes={
                    "interior_unresolved_a": (
                        interior_a
                    ),
                },
            )
        )

        score += 1

    # ------------------------------------------------------------
    # 3. Interior dominance
    # ------------------------------------------------------------
    #
    # If at least 80% of unresolved A-side observations occur in the
    # capture interior, boundary truncation is unlikely to explain most
    # of the mismatch pattern.

    if (
        interior_a > 0
        and interior_ratio >= 0.80
    ):
        supporting.append(
            Evidence(
                evidence_id=(
                    "loss-interior-dominant"
                ),
                evidence_type=(
                    EvidenceType.CORRELATION
                ),
                summary=(
                    f"{interior_ratio:.1%} of unresolved "
                    "upstream observations occur in the "
                    "capture interior."
                ),
                weight=1,
                attributes={
                    "interior_ratio": (
                        interior_ratio
                    ),
                },
            )
        )

        score += 1

    # ------------------------------------------------------------
    # 4. Directional asymmetry
    # ------------------------------------------------------------
    #
    # The previous rule required:
    #
    #     unresolved_b == 0
    #
    # That was too strict.
    #
    # A scenario such as:
    #
    #     A unresolved = 77
    #     B unresolved = 1
    #
    # is still overwhelmingly asymmetric.
    #
    # We therefore allow a small B-side residual when it is no more
    # than 10% of the A-side unresolved count.
    #
    # A minimum of five A-side observations prevents one isolated
    # packet from receiving the asymmetry bonus.

    if total_a >= 5:
        reverse_ratio = (
            context.unresolved_b
            / total_a
        )

        if reverse_ratio <= 0.10:
            supporting.append(
                Evidence(
                    evidence_id=(
                        "loss-directional-asymmetry"
                    ),
                    evidence_type=(
                        EvidenceType.CORRELATION
                    ),
                    summary=(
                        "Unresolved observations are strongly "
                        "asymmetric toward the upstream side."
                    ),
                    weight=1,
                    attributes={
                        "unresolved_a": (
                            total_a
                        ),
                        "unresolved_b": (
                            context.unresolved_b
                        ),
                        "reverse_ratio": (
                            reverse_ratio
                        ),
                    },
                )
            )

            score += 1

    # ------------------------------------------------------------
    # 5. Boundary-dominance penalty
    # ------------------------------------------------------------
    #
    # Boundary observations should weaken a finding only when they
    # represent a meaningful fraction of the unresolved evidence.
    #
    # Previous behavior:
    #
    #     ANY boundary observation -> -2
    #
    # New behavior:
    #
    #     >= 50% boundary -> -2
    #     >= 25% boundary -> -1
    #     < 25% boundary  -> no penalty

    if boundary_ratio >= 0.50:
        weakening.append(
            Evidence(
                evidence_id=(
                    "loss-boundary-dominant"
                ),
                evidence_type=(
                    EvidenceType.ARTIFACT_RISK
                ),
                summary=(
                    f"{boundary_ratio:.1%} of unresolved "
                    "upstream observations occur near "
                    "capture boundaries."
                ),
                weight=-2,
                attributes={
                    "boundary_ratio": (
                        boundary_ratio
                    ),
                },
            )
        )

        score -= 2

    elif boundary_ratio >= 0.25:
        weakening.append(
            Evidence(
                evidence_id=(
                    "loss-boundary-material"
                ),
                evidence_type=(
                    EvidenceType.ARTIFACT_RISK
                ),
                summary=(
                    f"{boundary_ratio:.1%} of unresolved "
                    "upstream observations occur near "
                    "capture boundaries."
                ),
                weight=-1,
                attributes={
                    "boundary_ratio": (
                        boundary_ratio
                    ),
                },
            )
        )

        score -= 1

    # ------------------------------------------------------------
    # Final decision
    # ------------------------------------------------------------

    if score <= 0:
        return None

    return Finding(
        category=(
            FindingCategory.PACKET_DISAPPEARANCE
        ),
        title=(
            "Packet disappearance between capture points"
        ),
        score=score,
        strength=strength_from_score(
            score
        ),
        summary=(
            "Upstream observations remain unresolved after "
            "exact and TCP sequence-range reconciliation."
        ),
        supporting_evidence=tuple(
            supporting
        ),
        weakening_evidence=tuple(
            weakening
        ),
        alternative_explanations=(
            "Capture loss at the downstream observation point.",
            "Packet transformation not yet modeled by WireBond.",
            "Retransmission or offload behavior not fully represented "
            "by the current reconciliation stage.",
        ),
        recommended_checks=(
            "Inspect retransmissions for the affected TCP sequence ranges.",
            "Review duplicate ACK and SACK behavior.",
            "Check capture-interface drop statistics if available.",
            "Confirm that unresolved observations are distributed "
            "throughout the capture rather than concentrated at boundaries.",
        ),
    )

def _duplication_finding(
    context: FindingContext,
) -> Finding | None:
    """Evaluate evidence for additional downstream observations."""

    supporting: list[Evidence] = []
    weakening: list[Evidence] = []

    score = 0

    if context.interior_unresolved_b > 0:
        supporting.append(
            Evidence(
                evidence_id="duplicate-interior-b",
                evidence_type=EvidenceType.CORRELATION,
                summary=(
                    f"{context.interior_unresolved_b} downstream "
                    "observations remain unresolved away from "
                    "capture boundaries."
                ),
                weight=3,
            )
        )

        score += 3

    if (
        context.unresolved_b > 0
        and context.unresolved_a == 0
    ):
        supporting.append(
            Evidence(
                evidence_id="duplicate-directional-asymmetry",
                evidence_type=EvidenceType.CORRELATION,
                summary=(
                    "Unresolved observations occur only on "
                    "the downstream side."
                ),
                weight=2,
            )
        )

        score += 2

    if context.boundary_unresolved_b > 0:
        weakening.append(
            Evidence(
                evidence_id="duplicate-boundary-risk",
                evidence_type=EvidenceType.ARTIFACT_RISK,
                summary=(
                    f"{context.boundary_unresolved_b} downstream "
                    "observations occur near a capture boundary."
                ),
                weight=-2,
            )
        )

        score -= 2

    if score <= 0:
        return None

    return Finding(
        category=FindingCategory.DUPLICATION,
        title="Additional downstream packet observations",
        score=score,
        strength=strength_from_score(score),
        summary=(
            "Additional downstream observations remain unresolved "
            "after segmentation-aware reconciliation."
        ),
        supporting_evidence=tuple(supporting),
        weakening_evidence=tuple(weakening),
        alternative_explanations=(
            "Capture-boundary mismatch.",
            "Unmodeled packet transformation.",
        ),
        recommended_checks=(
            "Inspect repeated full packet fingerprints.",
            "Compare IPv4 ID and TCP sequence ranges.",
            "Verify whether repeated observations occur throughout "
            "the trace or only at capture boundaries.",
        ),
    )


def _reordering_finding(
    context: FindingContext,
) -> Finding | None:
    """Evaluate evidence for packet order changes."""

    if (
        context.reordered_packets <= 0
        or context.reordering_inversions <= 0
    ):
        return None

    supporting = (
        Evidence(
            evidence_id="reorder-rank-change",
            evidence_type=EvidenceType.CORRELATION,
            summary=(
                f"{context.reordered_packets} matched packets "
                "changed relative rank between capture points."
            ),
            weight=3,
            attributes={
                "reordered_packets": context.reordered_packets,
                "inversions": context.reordering_inversions,
            },
        ),
    )

    score = 3

    if context.reordering_inversions >= 5:
        score += 1

    return Finding(
        category=FindingCategory.REORDERING,
        title="Cross-capture packet reordering",
        score=score,
        strength=strength_from_score(score),
        summary=(
            "Matched packets changed relative order within "
            "directional TCP flows."
        ),
        supporting_evidence=supporting,
        alternative_explanations=(
            "Capture scheduling effects if observation timestamps "
            "or interfaces are not comparable.",
        ),
        recommended_checks=(
            "Inspect affected directional TCP flows.",
            "Compare TCP out-of-order indicators with cross-capture ranks.",
        ),
    )


def generate_findings(
    context: FindingContext,
) -> list[Finding]:
    """Generate and rank deterministic findings."""

    candidates = [
        _latency_finding(context),
        _packet_disappearance_finding(context),
        _duplication_finding(context),
        _reordering_finding(context),
    ]

    findings = [
        finding
        for finding in candidates
        if finding is not None
    ]

    findings.sort(
        key=lambda finding: finding.score,
        reverse=True,
    )

    if not findings:
        findings.append(
            Finding(
                category=FindingCategory.INSUFFICIENT_EVIDENCE,
                title="Insufficient evidence for a strong finding",
                score=0,
                strength=EvidenceStrength.WEAK,
                summary=(
                    "The available observations do not currently "
                    "support a stronger deterministic hypothesis."
                ),
                recommended_checks=(
                    "Collect more traffic.",
                    "Verify both capture points observe the intended path.",
                    "Inspect additional TCP flows.",
                ),
            )
        )

    return findings
