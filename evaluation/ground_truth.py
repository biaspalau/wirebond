"""Ground-truth helpers for WireBond controlled experiments.

Ground truth comes from the lab scenario configuration or manifest.

It must remain separate from the PCAP analysis itself.

Otherwise WireBond would effectively be grading itself using information
that the analyzer was never supposed to know.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ScenarioGroundTruth:
    """Expected outcome for one controlled scenario."""

    scenario_id: str
    category: str
    configured_fault: str

    primary_expected_finding: str

    secondary_expected_finding: str | None

    use_for_tuning: bool
    use_for_final_eval: bool


def _parse_bool(value: str) -> bool:
    """Parse CSV booleans consistently."""

    return value.strip().lower() in {
        "true",
        "1",
        "yes",
    }


def load_ground_truth(
    path: Path,
) -> list[ScenarioGroundTruth]:
    """Load controlled scenario ground truth from CSV."""

    scenarios: list[
        ScenarioGroundTruth
    ] = []

    with path.open(
        newline="",
        encoding="utf-8",
    ) as handle:

        reader = csv.DictReader(
            handle
        )

        for row in reader:
            secondary = (
                row[
                    "secondary_expected_finding"
                ].strip()
            )

            scenarios.append(
                ScenarioGroundTruth(
                    scenario_id=row[
                        "scenario_id"
                    ].strip(),

                    category=row[
                        "category"
                    ].strip(),

                    configured_fault=row[
                        "configured_fault"
                    ].strip(),

                    primary_expected_finding=row[
                        "primary_expected_finding"
                    ].strip(),

                    secondary_expected_finding=(
                        secondary
                        if secondary
                        else None
                    ),

                    use_for_tuning=_parse_bool(
                        row[
                            "use_for_tuning"
                        ]
                    ),

                    use_for_final_eval=_parse_bool(
                        row[
                            "use_for_final_eval"
                        ]
                    ),
                )
            )

    return scenarios
