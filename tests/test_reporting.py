from pathlib import Path

from wirebond.findings.models import (
    Evidence,
    EvidenceStrength,
    EvidenceType,
    Finding,
    FindingCategory,
)
from wirebond.findings.snapshot import ComparisonAnalysisSnapshot
from wirebond.reporting import (
    build_report,
    report_to_json,
    write_report,
)


def make_snapshot() -> ComparisonAnalysisSnapshot:
    return ComparisonAnalysisSnapshot(
        capture_a="A.pcap",
        capture_b="B.pcap",
        target_ip="10.10.2.2",
        exact_matched=100,
        exact_only_a=10,
        exact_only_b=0,
        eligible_a=110,
        eligible_b=100,
        unresolved_a=10,
        unresolved_b=0,
        reconciled_a=0,
        reconciled_b=0,
        interior_unresolved_a=10,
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


def test_report_serializes_to_json() -> None:
    evidence = Evidence(
        evidence_id="loss-a",
        evidence_type=EvidenceType.CORRELATION,
        summary="Interior A-side observations remain unresolved.",
        weight=3,
    )

    finding = Finding(
        category=FindingCategory.PACKET_DISAPPEARANCE,
        title="Packet disappearance",
        score=3,
        strength=EvidenceStrength.MODERATE,
        summary="Evidence suggests packet disappearance.",
        supporting_evidence=(evidence,),
    )

    report = build_report(
        snapshot=make_snapshot(),
        findings=[finding],
    )

    text = report_to_json(report)

    assert '"schema_version": "1.0"' in text
    assert '"packet_disappearance"' in text
    assert '"payload_reordering_matched": 0' in text
    assert '"control_reordering_inversions": 0' in text


def test_report_writes_file(
    tmp_path: Path,
) -> None:
    report = build_report(
        snapshot=make_snapshot(),
        findings=[],
    )

    output = tmp_path / "report.json"

    write_report(
        report,
        output,
    )

    assert output.exists()

    text = output.read_text(
        encoding="utf-8"
    )

    assert '"capture_a": "A.pcap"' in text
    assert '"capture_b": "B.pcap"' in text
    assert '"payload_reordered_packets": 0' in text
