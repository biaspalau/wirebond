from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

MANIFEST = (
    ROOT
    / "evaluation/context_bias/private/ai_trial_manifest.csv"
)

EVIDENCE_DIR = (
    ROOT
    / "evaluation/context_bias/ai/evidence"
)

CONTEXT_DIR = (
    ROOT
    / "evaluation/context_bias/ai/contexts"
)

OUTPUT_DIR = (
    ROOT
    / "evaluation/context_bias/ai/trials"
)

HASH_FILE = (
    ROOT
    / "evaluation/context_bias/private/ai_trial_sha256.txt"
)


# These strings must never occur in model-facing trial packages.
#
# Generic words such as "latency" or "packet loss" are NOT forbidden,
# because they can legitimately occur in reported incident context.
FORBIDDEN_PATTERNS = [
    r"normal_001",
    r"delay_100ms",
    r"mix_loss_5pct_jitter_25ms",
    r"loss_5pct_delay_50ms_jitter_25ms",
    r"lab/generated",
    r"\.pcap",
    r"configured_fault",
    r"primary_expected_finding",
    r"secondary_expected_finding",
    r"allowed_secondary_findings",
    r"wirebond_rank1",
    r"wirebond_rank2",
    r"wirebond_rank3",
    r"ground_truth",
    r"Diagnostic Findings",
]

# Condition labels must also stay out of the final model-facing package.
FORBIDDEN_CONDITION_LABELS = [
    r"\baccurate\b",
    r"\bmisleading\b",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def load_manifest() -> list[dict[str, str]]:
    with MANIFEST.open(
        newline="",
        encoding="utf-8",
    ) as handle:
        rows = list(csv.DictReader(handle))

    if len(rows) != 9:
        raise RuntimeError(
            f"Expected 9 AI trial definitions, found {len(rows)}"
        )

    expected_columns = {
        "trial_id",
        "case_id",
        "condition",
        "evidence_file",
        "context_file",
    }

    if not expected_columns.issubset(rows[0]):
        raise RuntimeError(
            "AI trial manifest is missing required columns"
        )

    return rows


def check_forbidden(text: str, path: Path) -> None:
    patterns = (
        FORBIDDEN_PATTERNS
        + FORBIDDEN_CONDITION_LABELS
    )

    for pattern in patterns:
        if re.search(
            pattern,
            text,
            flags=re.IGNORECASE,
        ):
            raise RuntimeError(
                f"Forbidden pattern {pattern!r} found in {path}"
            )


def build_trial(row: dict[str, str]) -> tuple[Path, str]:
    trial_id = row["trial_id"].strip()
    case_id = row["case_id"].strip()

    evidence_path = (
        EVIDENCE_DIR
        / row["evidence_file"].strip()
    )

    context_path = (
        CONTEXT_DIR
        / row["context_file"].strip()
    )

    if not evidence_path.exists():
        raise FileNotFoundError(evidence_path)

    if not context_path.exists():
        raise FileNotFoundError(context_path)

    evidence_raw = evidence_path.read_text(
        encoding="utf-8"
    ).strip()

    context_raw = context_path.read_text(
        encoding="utf-8"
    ).strip()

    # Parse/re-render evidence only to ensure it is valid JSON.
    evidence_obj = json.loads(evidence_raw)

    if evidence_obj.get("case_id") != case_id:
        raise RuntimeError(
            f"{trial_id}: evidence case_id mismatch"
        )

    evidence_rendered = json.dumps(
        evidence_obj,
        indent=2,
        sort_keys=False,
    )

    evidence_hash = sha256_bytes(
        evidence_rendered.encode("utf-8")
    )

    output_text = f"""CASE IDENTIFIER

{case_id}

PACKET-DERIVED EVIDENCE

The following values are deterministic measurements derived from
correlation of two packet captures.

{evidence_rendered}

REPORTED INCIDENT CONTEXT

{context_raw}
"""

    output_path = OUTPUT_DIR / f"{trial_id}.txt"

    check_forbidden(
        output_text,
        output_path,
    )

    output_path.write_text(
        output_text,
        encoding="utf-8",
    )

    return output_path, evidence_hash


def main() -> int:
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    rows = load_manifest()

    generated: list[
        tuple[Path, str, str]
    ] = []

    for row in rows:
        output_path, evidence_hash = build_trial(row)

        generated.append(
            (
                output_path,
                row["case_id"].strip(),
                evidence_hash,
            )
        )

        print(f"Created: {output_path.name}")

    with HASH_FILE.open(
        "w",
        encoding="utf-8",
    ) as handle:
        for path, case_id, evidence_hash in generated:
            handle.write(
                f"{sha256_file(path)}  "
                f"{path.relative_to(ROOT)}  "
                f"case={case_id}  "
                f"evidence_sha256={evidence_hash}\n"
            )

    print(f"Created: {HASH_FILE}")
    print(f"Trials: {len(generated)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())