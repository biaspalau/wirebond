"""Structured evidence and finding models for WireBond."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class EvidenceType(str, StrEnum):
    """Type of evidence produced by deterministic WireBond analysis."""

    OBSERVATION = "observation"
    CORRELATION = "correlation"
    ARTIFACT_RISK = "artifact_risk"
    CONTRADICTING = "contradicting"


class FindingCategory(str, StrEnum):
    """Initial deterministic finding categories."""

    LATENCY = "latency"
    PACKET_DISAPPEARANCE = "packet_disappearance"
    DUPLICATION = "duplication"
    REORDERING = "reordering"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class EvidenceStrength(str, StrEnum):
    """Human-readable deterministic evidence-strength label."""

    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"


@dataclass(frozen=True)
class PacketReference:
    """Reference to one supporting packet observation."""

    capture_id: str
    frame_number: int


@dataclass(frozen=True)
class Evidence:
    """One deterministic item of evidence."""

    evidence_id: str
    evidence_type: EvidenceType

    summary: str

    weight: int

    packet_references: tuple[PacketReference, ...] = ()

    attributes: dict[str, Any] = field(
        default_factory=dict
    )


@dataclass(frozen=True)
class Finding:
    """One ranked WireBond diagnostic hypothesis."""

    category: FindingCategory

    title: str

    score: int

    strength: EvidenceStrength

    summary: str

    supporting_evidence: tuple[Evidence, ...] = ()

    weakening_evidence: tuple[Evidence, ...] = ()

    alternative_explanations: tuple[str, ...] = ()

    recommended_checks: tuple[str, ...] = ()
