from wirebond.models import (
    Evidence,
    Finding,
    FindingCategory,
    FlowKey,
    Severity,
)


def test_create_flow_key():
    flow = FlowKey(
        protocol="TCP",
        src_ip="10.0.0.1",
        src_port=50000,
        dst_ip="10.0.0.2",
        dst_port=443,
    )

    assert flow.protocol == "TCP"
    assert flow.dst_port == 443


def test_create_evidence():
    evidence = Evidence(
        evidence_id="E001",
        evidence_type="FAST_RETRANSMISSION",
        packet_numbers=[100],
        description="TCP fast retransmission observed",
    )

    assert evidence.evidence_id == "E001"
    assert evidence.packet_numbers == [100]


def test_create_finding():
    finding = Finding(
        finding_id="WB-001",
        category=FindingCategory.PACKET_LOSS,
        title="Probable packet loss",
        severity=Severity.HIGH,
        confidence=0.91,
        description="Multiple loss indicators were correlated.",
        evidence_ids=["E001", "E002"],
    )

    assert finding.confidence == 0.91
    assert finding.category == FindingCategory.PACKET_LOSS