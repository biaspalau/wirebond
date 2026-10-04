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

# #=====================================

# def _latency_finding(
#     context: FindingContext,
# ) -> Finding | None:
#     """Evaluate evidence for elevated path delay."""

#     supporting: list[Evidence] = []
#     weakening: list[Evidence] = []

#     score = 0

#     median_delta = context.median_delta_ms

#     if median_delta is None:
#         return None

#     # Initial thresholds are engineering defaults for controlled lab
#     # experiments. They must later be tuned/evaluated against the
#     # scenario dataset.
#     if median_delta >= 100:
#         supporting.append(
#             Evidence(
#                 evidence_id="latency-median-high",
#                 evidence_type=EvidenceType.OBSERVATION,
#                 summary=(
#                     "Median matched-packet timestamp delta "
#                     f"is {median_delta:.3f} ms."
#                 ),
#                 weight=3,
#                 attributes={
#                     "median_delta_ms": median_delta,
#                 },
#             )
#         )
#         score += 3

#     elif median_delta >= 20:
#         supporting.append(
#             Evidence(
#                 evidence_id="latency-median-elevated",
#                 evidence_type=EvidenceType.OBSERVATION,
#                 summary=(
#                     "Median matched-packet timestamp delta "
#                     f"is elevated at {median_delta:.3f} ms."
#                 ),
#                 weight=2,
#                 attributes={
#                     "median_delta_ms": median_delta,
#                 },
#             )
#         )
#         score += 2

#     if (
#         context.p95_delta_ms is not None
#         and median_delta > 0
#         and context.p95_delta_ms >= median_delta * 1.5
#     ):
#         supporting.append(
#             Evidence(
#                 evidence_id="latency-tail-spread",
#                 evidence_type=EvidenceType.OBSERVATION,
#                 summary=(
#                     "Upper timing distribution is substantially "
#                     "above the median."
#                 ),
#                 weight=1,
#                 attributes={
#                     "median_delta_ms": median_delta,
#                     "p95_delta_ms": context.p95_delta_ms,
#                 },
#             )
#         )
#         score += 1

#     if context.exact_matched < 10:
#         weakening.append(
#             Evidence(
#                 evidence_id="latency-small-sample",
#                 evidence_type=EvidenceType.ARTIFACT_RISK,
#                 summary=(
#                     "Too few exact packet matches are available "
#                     "for strong timing inference."
#                 ),
#                 weight=-2,
#                 attributes={
#                     "matched_packets": context.exact_matched,
#                 },
#             )
#         )
#         score -= 2

#     if score <= 0:
#         return None

#     return Finding(
#         category=FindingCategory.LATENCY,
#         title="Elevated cross-capture timing",
#         score=score,
#         strength=strength_from_score(score),
#         summary=(
#             "Matched packet observations show an elevated "
#             "cross-capture timestamp difference."
#         ),
#         supporting_evidence=tuple(supporting),
#         weakening_evidence=tuple(weakening),
#         alternative_explanations=(
#             "Capture-clock offset if captures were recorded "
#             "on independent systems.",
#             "Queueing or rate shaping rather than fixed propagation delay.",
#         ),
#         recommended_checks=(
#             "Review timing separately by traffic direction.",
#             "Verify capture clocks are aligned.",
#             "Inspect P95, IQR, and standard deviation for jitter.",
#         ),
#     )


def _packet_disappearance_finding(
    context: FindingContext,
) -> Finding | None:
    """Evaluate evidence for packet disappearance between capture points."""

    supporting: list[Evidence] = []
    weakening: list[Evidence] = []

    score = 0

    if context.interior_unresolved_a > 0:
        supporting.append(
            Evidence(
                evidence_id="loss-interior-a",
                evidence_type=EvidenceType.CORRELATION,
                summary=(
                    f"{context.interior_unresolved_a} upstream "
                    "observations remain unresolved downstream "
                    "away from capture boundaries."
                ),
                weight=3,
                attributes={
                    "interior_unresolved_a": (
                        context.interior_unresolved_a
                    )
                },
            )
        )

        score += 3

    if (
        context.unresolved_a > 0
        and context.unresolved_b == 0
    ):
        supporting.append(
            Evidence(
                evidence_id="loss-directional-asymmetry",
                evidence_type=EvidenceType.CORRELATION,
                summary=(
                    "Unresolved observations occur only on "
                    "the upstream side."
                ),
                weight=2,
            )
        )

        score += 2

    if context.boundary_unresolved_a > 0:
        weakening.append(
            Evidence(
                evidence_id="loss-boundary-risk",
                evidence_type=EvidenceType.ARTIFACT_RISK,
                summary=(
                    f"{context.boundary_unresolved_a} unresolved "
                    "upstream observations occur near a capture boundary."
                ),
                weight=-2,
            )
        )

        score -= 2

    if score <= 0:
        return None

    return Finding(
        category=FindingCategory.PACKET_DISAPPEARANCE,
        title="Packet disappearance between capture points",
        score=score,
        strength=strength_from_score(score),
        summary=(
            "Upstream observations remain unresolved after "
            "exact and sequence-range reconciliation."
        ),
        supporting_evidence=tuple(supporting),
        weakening_evidence=tuple(weakening),
        alternative_explanations=(
            "Capture loss at the downstream observation point.",
            "Packet transformation not yet modeled by WireBond.",
        ),
        recommended_checks=(
            "Inspect retransmissions for the affected TCP sequence ranges.",
            "Review duplicate ACK and SACK behavior.",
            "Check capture-interface drop statistics if available.",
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
