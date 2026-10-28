from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

MAPPING_FILE = ROOT / "evaluation/context_bias/private/case_mapping.csv"
SOURCE_REPORT_DIR = ROOT / "evaluation/held_out/reports"
OUTPUT_DIR = ROOT / "evaluation/context_bias/ai/evidence"


# Only packet-derived measurement fields are allowed into AI evidence.
# capture_a and capture_b are deliberately excluded because their paths
# reveal the configured scenario.
ALLOWED_SNAPSHOT_FIELDS = [
    "target_ip",
    "exact_matched",
    "exact_only_a",
    "exact_only_b",
    "eligible_a",
    "eligible_b",
    "unresolved_a",
    "unresolved_b",
    "reconciled_a",
    "reconciled_b",
    "interior_unresolved_a",
    "interior_unresolved_b",
    "boundary_unresolved_a",
    "boundary_unresolved_b",
    "median_delta_ms",
    "mean_delta_ms",
    "stddev_delta_ms",
    "p25_delta_ms",
    "p75_delta_ms",
    "p95_delta_ms",
    "iqr_delta_ms",
    "min_delta_ms",
    "max_delta_ms",
    "reordered_packets",
    "reordering_inversions",
    "payload_reordering_matched",
    "payload_reordered_packets",
    "payload_reordering_inversions",
    "control_reordering_inversions",
    "directions",
]


# Strings that must never appear in generated AI evidence.
FORBIDDEN_PATTERNS = [
    r"normal_001",
    r"delay_100ms",
    r"mix_loss_5pct_jitter_25ms",
    r"loss_5pct",
    r"jitter_25ms",
    r"lab/generated",
    r"\.pcap",
    r"configured_fault",
    r"primary_expected_finding",
    r"secondary_expected_finding",
    r"allowed_secondary_findings",
    r"Diagnostic Findings",
    r"Interpretation",
]


def load_case_mapping() -> list[dict[str, str]]:
    with MAPPING_FILE.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    required_columns = {"case_id", "source_scenario"}

    if not rows:
        raise RuntimeError("case_mapping.csv is empty")

    if not required_columns.issubset(rows[0]):
        raise RuntimeError(
            f"case_mapping.csv must contain columns: {sorted(required_columns)}"
        )

    return rows


def validate_no_forbidden_strings(value: Any, location: str = "root") -> None:
    """
    Recursively inspect generated evidence and fail if a value contains
    scenario names, paths, PCAP filenames, or ground-truth terminology.
    """

    if isinstance(value, str):
        for pattern in FORBIDDEN_PATTERNS:
            if re.search(pattern, value, flags=re.IGNORECASE):
                raise RuntimeError(
                    f"Forbidden value matched at {location}: "
                    f"pattern={pattern!r}, value={value!r}"
                )

    elif isinstance(value, dict):
        for key, child in value.items():
            validate_no_forbidden_strings(
                key,
                f"{location}.<key>",
            )
            validate_no_forbidden_strings(
                child,
                f"{location}.{key}",
            )

    elif isinstance(value, list):
        for index, child in enumerate(value):
            validate_no_forbidden_strings(
                child,
                f"{location}[{index}]",
            )


def build_evidence(case_id: str, source_scenario: str) -> dict[str, Any]:
    source_path = SOURCE_REPORT_DIR / f"{source_scenario}.json"

    if not source_path.exists():
        raise FileNotFoundError(f"Missing source report: {source_path}")

    report = json.loads(source_path.read_text(encoding="utf-8"))

    if "snapshot" not in report:
        raise RuntimeError(f"Report has no snapshot: {source_path}")

    snapshot = report["snapshot"]

    measurements: dict[str, Any] = {}

    for field in ALLOWED_SNAPSHOT_FIELDS:
        if field in snapshot:
            measurements[field] = snapshot[field]

    # Critical controls.
    forbidden_source_fields = {"capture_a", "capture_b"}

    leaked_fields = forbidden_source_fields.intersection(measurements)

    if leaked_fields:
        raise RuntimeError(
            f"Capture path fields leaked into evidence: {sorted(leaked_fields)}"
        )

    evidence = {
        "evidence_schema_version": "1.0",
        "case_id": case_id,
        "evidence_type": "packet-derived deterministic measurements",
        "measurement_scope": (
            "Measurements produced from correlation of two packet captures. "
            "No configured-fault label, ground truth, or ranked diagnostic "
            "finding is included."
        ),
        "measurements": measurements,
    }

    validate_no_forbidden_strings(evidence)

    return evidence


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rows = load_case_mapping()

    generated: list[Path] = []

    for row in rows:
        case_id = row["case_id"].strip()
        source_scenario = row["source_scenario"].strip()

        evidence = build_evidence(case_id, source_scenario)

        output_path = OUTPUT_DIR / f"{case_id}_evidence.json"

        output_path.write_text(
            json.dumps(
                evidence,
                indent=2,
                sort_keys=False,
            )
            + "\n",
            encoding="utf-8",
        )

        generated.append(output_path)

        print(f"Created: {output_path}")

    hash_path = (
        ROOT
        / "evaluation/context_bias/private/evidence_sha256.txt"
    )

    with hash_path.open("w", encoding="utf-8") as handle:
        for path in sorted(generated):
            relative_path = path.relative_to(ROOT)
            handle.write(
                f"{sha256_file(path)}  {relative_path}\n"
            )

    print(f"Created: {hash_path}")
    print(f"Evidence files: {len(generated)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())