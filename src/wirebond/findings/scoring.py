"""Deterministic finding-score utilities."""

from __future__ import annotations

from wirebond.findings.models import EvidenceStrength


def strength_from_score(score: int) -> EvidenceStrength:
    """Convert deterministic evidence score to a human-readable label.

    These are evidence-strength bands, not probabilities.
    """

    if score >= 6:
        return EvidenceStrength.STRONG

    if score >= 3:
        return EvidenceStrength.MODERATE

    return EvidenceStrength.WEAK
