from wirebond.findings.models import (
    Evidence,
    EvidenceStrength,
    EvidenceType,
    Finding,
    FindingCategory,
    PacketReference,
)


def test_evidence_model() -> None:
    evidence = Evidence(
        evidence_id="loss-1",
        evidence_type=EvidenceType.CORRELATION,
        summary="Packet seen at A but unresolved at B.",
        weight=3,
        packet_references=(
            PacketReference(
                capture_id="capture_a",
                frame_number=100,
            ),
        ),
    )

    assert evidence.weight == 3
    assert evidence.packet_references[0].frame_number == 100


def test_finding_model() -> None:
    evidence = Evidence(
        evidence_id="delay-1",
        evidence_type=EvidenceType.OBSERVATION,
        summary="Median forward timestamp delta exceeded threshold.",
        weight=3,
    )

    finding = Finding(
        category=FindingCategory.LATENCY,
        title="Elevated path delay",
        score=6,
        strength=EvidenceStrength.STRONG,
        summary="Matched packets show sustained downstream delay.",
        supporting_evidence=(evidence,),
    )

    assert finding.score == 6
    assert finding.strength == EvidenceStrength.STRONG
