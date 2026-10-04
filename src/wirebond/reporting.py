"""Machine-readable WireBond investigation reporting.

The JSON report produced by this module is intended to become the common
interface between:

1. deterministic packet analysis;
2. findings/ranking;
3. evaluation tooling;
4. optional AI explanation.

The AI layer should consume this structured report rather than attempting
to reconstruct packet evidence independently.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from wirebond.findings.models import Finding
from wirebond.findings.snapshot import (
    ComparisonAnalysisSnapshot,
)


@dataclass(frozen=True)
class InvestigationReport:
    """Complete deterministic WireBond comparison report."""

    schema_version: str

    snapshot: ComparisonAnalysisSnapshot

    findings: tuple[Finding, ...]


def build_report(
    *,
    snapshot: ComparisonAnalysisSnapshot,
    findings: list[Finding],
) -> InvestigationReport:
    """Create the deterministic investigation report."""

    return InvestigationReport(
        schema_version="1.0",
        snapshot=snapshot,
        findings=tuple(findings),
    )


def report_to_dict(
    report: InvestigationReport,
) -> dict:
    """Convert a report to ordinary Python structures.

    dataclasses.asdict() recursively converts nested dataclasses.

    Enum values still need normalization before JSON serialization,
    which is handled by the JSON encoder below.
    """

    return asdict(report)


def _json_default(value: object) -> object:
    """Convert objects not directly supported by json.dumps().

    WireBond models use string-based Enum classes. Returning .value
    preserves simple JSON strings such as:

        "latency"
        "strong"
        "correlation"
    """

    enum_value = getattr(
        value,
        "value",
        None,
    )

    if enum_value is not None:
        return enum_value

    raise TypeError(
        f"Object of type "
        f"{type(value).__name__} "
        f"is not JSON serializable"
    )


def report_to_json(
    report: InvestigationReport,
) -> str:
    """Serialize the report as formatted deterministic JSON."""

    return json.dumps(
        report_to_dict(report),
        indent=2,
        default=_json_default,
    )


def write_report(
    report: InvestigationReport,
    output_path: Path,
) -> None:
    """Write one WireBond JSON investigation report."""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        report_to_json(report),
        encoding="utf-8",
    )
