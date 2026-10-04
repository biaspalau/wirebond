"""High-level deterministic WireBond findings engine.

This module contains the orchestration path from normalized packet-analysis
measurements to a complete investigation report.

No AI is involved here.
"""

from __future__ import annotations

from wirebond.findings.adapter import (
    finding_context_from_snapshot,
)
from wirebond.findings.rules import (
    generate_findings,
)
from wirebond.findings.snapshot import (
    ComparisonAnalysisSnapshot,
)
from wirebond.reporting import (
    InvestigationReport,
    build_report,
)


def analyze_snapshot(
    snapshot: ComparisonAnalysisSnapshot,
) -> InvestigationReport:
    """Generate deterministic findings for one comparison snapshot.

    Processing path:

        snapshot
            ↓
        FindingContext
            ↓
        deterministic rule evaluation
            ↓
        ranked findings
            ↓
        InvestigationReport
    """

    context = finding_context_from_snapshot(
        snapshot
    )

    findings = generate_findings(
        context
    )

    return build_report(
        snapshot=snapshot,
        findings=findings,
    )
