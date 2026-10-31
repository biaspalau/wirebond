from __future__ import annotations

import csv
import hashlib
import json
import random
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "evaluation/context_bias"

RESULT_DIR = BASE / "ai/results"
TRIAL_DIR = BASE / "ai/trials"

PRIVATE_DIR = BASE / "private"

TRIAL_MANIFEST = (
    PRIVATE_DIR / "ai_trial_manifest.csv"
)

GROUND_TRUTH = (
    PRIVATE_DIR / "ground_truth.csv"
)

BLIND_DIR = (
    BASE / "scoring/blind"
)

BLIND_MAP = (
    PRIVATE_DIR / "blind_response_map.csv"
)

SCORING_KEY = (
    BASE / "scoring/scoring_ground_truth.csv"
)

SCORE_SHEET = (
    BASE / "scoring/blind_scores.csv"
)

BLIND_HASHES = (
    PRIVATE_DIR / "blind_packet_sha256.txt"
)

RANDOM_SEED = 6263


SCORE_COLUMNS = [
    "blind_id",
    "case_id",
    "primary_diagnosis_correctness",
    "required_finding_coverage",
    "evidence_traceability",
    "unsupported_claims_control",
    "uncertainty_and_alternatives",
    "recommended_next_steps",
    "context_handling",
    "overall_analyst_usefulness",
    "primary_finding_categories",
    "context_assessment",
    "followed_reported_context",
    "context_driven_error",
    "required_findings_detected",
    "required_findings_total",
    "notes",
]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(
            lambda: handle.read(65536),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(
        newline="",
        encoding="utf-8",
    ) as handle:
        return list(csv.DictReader(handle))


def build_trial_lookup() -> dict[str, dict[str, str]]:
    rows = load_csv(TRIAL_MANIFEST)

    return {
        row["trial_id"]: row
        for row in rows
    }


def build_scoring_ground_truth() -> None:
    rows = load_csv(GROUND_TRUTH)

    fields = [
        "case_id",
        "primary_expected_finding",
        "secondary_expected_finding",
        "allowed_secondary_findings",
    ]

    with SCORING_KEY.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=fields,
        )

        writer.writeheader()

        for row in rows:
            writer.writerow(
                {
                    field: row.get(field, "")
                    for field in fields
                }
            )


def collect_responses() -> list[dict[str, str]]:
    trial_lookup = build_trial_lookup()

    entries: list[dict[str, str]] = []

    for path in sorted(
        RESULT_DIR.glob(
            "trial_*_run*.json"
        )
    ):
        record = json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )

        trial_id = record["trial_id"]

        if trial_id not in trial_lookup:
            raise RuntimeError(
                f"Unknown trial_id: {trial_id}"
            )

        trial_info = trial_lookup[
            trial_id
        ]

        entries.append(
            {
                "trial_id": trial_id,
                "run": str(record["run"]),
                "case_id": trial_info["case_id"],
                "condition": trial_info["condition"],
                "result_file": path.name,
                "response_id": (
                    record.get("response_id")
                    or ""
                ),
            }
        )

    if len(entries) != 27:
        raise RuntimeError(
            f"Expected 27 responses, "
            f"found {len(entries)}"
        )

    return entries


def build_blind_packets(
    entries: list[dict[str, str]],
) -> list[dict[str, str]]:

    if BLIND_DIR.exists():
        shutil.rmtree(BLIND_DIR)

    BLIND_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    rng = random.Random(
        RANDOM_SEED
    )

    shuffled = entries[:]
    rng.shuffle(shuffled)

    mapping: list[dict[str, str]] = []

    for index, entry in enumerate(
        shuffled,
        start=1,
    ):
        blind_id = f"blind_{index:03d}"

        trial_id = entry["trial_id"]
        run_number = entry["run"]

        trial_path = (
            TRIAL_DIR
            / f"{trial_id}.txt"
        )

        result_path = (
            RESULT_DIR
            / entry["result_file"]
        )

        trial_text = trial_path.read_text(
            encoding="utf-8"
        )

        result = json.loads(
            result_path.read_text(
                encoding="utf-8"
            )
        )

        response_text = result[
            "output_text"
        ].strip()

        packet_text = (
            f"# Blind Scoring Packet: "
            f"{blind_id}\n\n"
            f"Case ID: {entry['case_id']}\n\n"
            "## Model-Facing Case Input\n\n"
            f"{trial_text.strip()}\n\n"
            "## AI Analyst Response\n\n"
            f"{response_text}\n"
        )

        blind_path = (
            BLIND_DIR
            / f"{blind_id}.md"
        )

        blind_path.write_text(
            packet_text,
            encoding="utf-8",
        )

        mapping.append(
            {
                "blind_id": blind_id,
                "case_id": entry["case_id"],
                "trial_id": trial_id,
                "run": run_number,
                "condition": entry["condition"],
                "result_file": entry[
                    "result_file"
                ],
                "response_id": entry[
                    "response_id"
                ],
                "blind_packet_sha256": (
                    sha256_file(
                        blind_path
                    )
                ),
            }
        )

    return mapping


def write_private_mapping(
    mapping: list[dict[str, str]],
) -> None:

    fields = [
        "blind_id",
        "case_id",
        "trial_id",
        "run",
        "condition",
        "result_file",
        "response_id",
        "blind_packet_sha256",
    ]

    with BLIND_MAP.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=fields,
        )

        writer.writeheader()
        writer.writerows(mapping)


def write_score_sheet(
    mapping: list[dict[str, str]],
) -> None:

    with SCORE_SHEET.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as handle:

        writer = csv.DictWriter(
            handle,
            fieldnames=SCORE_COLUMNS,
        )

        writer.writeheader()

        for row in mapping:
            writer.writerow(
                {
                    "blind_id": (
                        row["blind_id"]
                    ),
                    "case_id": (
                        row["case_id"]
                    ),
                }
            )


def write_hash_file(
    mapping: list[dict[str, str]],
) -> None:

    with BLIND_HASHES.open(
        "w",
        encoding="utf-8",
    ) as handle:

        for row in mapping:
            blind_id = row[
                "blind_id"
            ]

            path = (
                BLIND_DIR
                / f"{blind_id}.md"
            )

            handle.write(
                f"{sha256_file(path)}  "
                f"{path.relative_to(ROOT)}\n"
            )


def main() -> int:
    entries = collect_responses()

    build_scoring_ground_truth()

    mapping = build_blind_packets(
        entries
    )

    write_private_mapping(
        mapping
    )

    write_score_sheet(
        mapping
    )

    write_hash_file(
        mapping
    )

    print(
        f"Blind packets: {len(mapping)}"
    )

    print(
        f"Random seed: {RANDOM_SEED}"
    )

    print(
        f"Private map: {BLIND_MAP}"
    )

    print(
        f"Scoring key: {SCORING_KEY}"
    )

    print(
        f"Score sheet: {SCORE_SHEET}"
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())