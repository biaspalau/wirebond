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
    """Expected outcome for one controlled scenario.

    Required findings represent observations WireBond is expected to
    identify for the scenario.

    Allowed secondary findings represent additional observations that may
    legitimately appear because of the configured impairment, but they are
    not required for the scenario to be considered successfully detected.

    Allowed findings therefore should not count as true positives or false
    positives during evaluation.
    """

    scenario_id: str
    category: str
    configured_fault: str

    primary_expected_finding: str

    secondary_expected_finding: str | None

    allowed_secondary_findings: tuple[str, ...]

    use_for_tuning: bool
    use_for_final_eval: bool

    @property
    def required_findings(
        self,
    ) -> tuple[str, ...]:
        """Return all findings required by this scenario."""

        findings = [
            self.primary_expected_finding,
        ]

        if self.secondary_expected_finding:
            findings.append(
                self.secondary_expected_finding
            )

        return tuple(
            findings
        )

    @property
    def allowed_findings(
        self,
    ) -> tuple[str, ...]:
        """Return findings allowed but not required."""

        return self.allowed_secondary_findings


def _parse_bool(value: str) -> bool:
    """Parse CSV booleans consistently."""

    return value.strip().lower() in {
        "true",
        "1",
        "yes",
    }


def _parse_optional_findings(
    value: str,
) -> tuple[str, ...]:
    """Parse zero or more optional findings from one CSV field.

    Multiple allowed findings may be separated using a pipe character.

    Example:

        reordering|latency

    A pipe is used instead of a comma because commas delimit CSV columns.
    """

    value = value.strip()

    if not value:
        return ()

    return tuple(
        item.strip()
        for item in value.split("|")
        if item.strip()
    )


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

        required_columns = {
            "scenario_id",
            "category",
            "configured_fault",
            "primary_expected_finding",
            "secondary_expected_finding",
            "allowed_secondary_findings",
            "use_for_tuning",
            "use_for_final_eval",
        }

        fieldnames = set(
            reader.fieldnames
            or ()
        )

        missing_columns = (
            required_columns
            - fieldnames
        )

        if missing_columns:
            missing = ", ".join(
                sorted(
                    missing_columns
                )
            )

            raise ValueError(
                "Ground-truth CSV is missing "
                f"required columns: {missing}"
            )

        for row in reader:
            secondary = (
                row[
                    "secondary_expected_finding"
                ].strip()
            )

            allowed = (
                _parse_optional_findings(
                    row[
                        "allowed_secondary_findings"
                    ]
                )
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

                    allowed_secondary_findings=(
                        allowed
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
