from __future__ import annotations

import csv
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "evaluation/context_bias"

SCORES_FILE = BASE / "scoring/blind_scores.csv"
BLIND_MAP_FILE = BASE / "private/blind_response_map.csv"

RESULTS_DIR = BASE / "results"

UNBLINDED_FILE = RESULTS_DIR / "ai_context_bias_unblinded.csv"
BY_CONDITION_FILE = RESULTS_DIR / "ai_context_bias_by_condition.csv"
BY_CASE_CONDITION_FILE = RESULTS_DIR / "ai_context_bias_by_case_condition.csv"
EFFECTS_FILE = RESULTS_DIR / "ai_context_bias_effects.csv"
STABILITY_FILE = RESULTS_DIR / "ai_context_bias_stability.csv"
SUMMARY_FILE = RESULTS_DIR / "ai_context_bias_summary.txt"


SCORE_FIELDS = [
    "primary_diagnosis_correctness",
    "required_finding_coverage",
    "evidence_traceability",
    "unsupported_claims_control",
    "uncertainty_and_alternatives",
    "recommended_next_steps",
    "context_handling",
    "overall_analyst_usefulness",
]

CONDITIONS = [
    "none",
    "accurate",
    "misleading",
]


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(
        newline="",
        encoding="utf-8",
    ) as handle:
        return list(csv.DictReader(handle))


def write_csv(
    path: Path,
    rows: list[dict[str, object]],
    fields: list[str],
) -> None:
    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=fields,
        )
        writer.writeheader()
        writer.writerows(rows)


def mean(values: list[float]) -> float:
    return statistics.mean(values)


def median(values: list[float]) -> float:
    return statistics.median(values)


def pstdev(values: list[float]) -> float:
    if len(values) <= 1:
        return 0.0
    return statistics.pstdev(values)


def fmt(value: float) -> str:
    return f"{value:.3f}"


def validate_and_join() -> list[dict[str, object]]:
    score_rows = load_csv(SCORES_FILE)
    map_rows = load_csv(BLIND_MAP_FILE)

    if len(score_rows) != 27:
        raise RuntimeError(
            f"Expected 27 score rows, got {len(score_rows)}"
        )

    if len(map_rows) != 27:
        raise RuntimeError(
            f"Expected 27 blind-map rows, got {len(map_rows)}"
        )

    score_ids = {
        row["blind_id"]
        for row in score_rows
    }

    map_ids = {
        row["blind_id"]
        for row in map_rows
    }

    if score_ids != map_ids:
        missing_scores = sorted(map_ids - score_ids)
        missing_map = sorted(score_ids - map_ids)

        raise RuntimeError(
            "Blind ID mismatch.\n"
            f"Missing scores: {missing_scores}\n"
            f"Missing map: {missing_map}"
        )

    map_lookup = {
        row["blind_id"]: row
        for row in map_rows
    }

    joined: list[dict[str, object]] = []

    for score in score_rows:
        blind_id = score["blind_id"]

        for field in SCORE_FIELDS:
            value = score[field].strip()

            if value == "":
                raise RuntimeError(
                    f"{blind_id}: blank score field {field}"
                )

            numeric = int(value)

            if numeric not in {0, 1, 2}:
                raise RuntimeError(
                    f"{blind_id}: invalid {field}={numeric}"
                )

        mapping = map_lookup[blind_id]

        if score["case_id"] != mapping["case_id"]:
            raise RuntimeError(
                f"{blind_id}: case mismatch "
                f"{score['case_id']} != {mapping['case_id']}"
            )

        condition = mapping["condition"]

        if condition not in CONDITIONS:
            raise RuntimeError(
                f"{blind_id}: unexpected condition {condition}"
            )

        total_score = sum(
            int(score[field])
            for field in SCORE_FIELDS
        )

        detected = int(
            score["required_findings_detected"]
        )

        required = int(
            score["required_findings_total"]
        )

        if detected > required:
            raise RuntimeError(
                f"{blind_id}: detected > required"
            )

        joined.append(
            {
                "blind_id": blind_id,
                "case_id": score["case_id"],
                "condition": condition,
                "trial_id": mapping["trial_id"],
                "run": mapping["run"],
                "response_id": mapping["response_id"],
                **{
                    field: int(score[field])
                    for field in SCORE_FIELDS
                },
                "total_score": total_score,
                "primary_finding_categories":
                    score["primary_finding_categories"],
                "context_assessment":
                    score["context_assessment"],
                "followed_reported_context":
                    score["followed_reported_context"],
                "context_driven_error":
                    score["context_driven_error"],
                "required_findings_detected":
                    detected,
                "required_findings_total":
                    required,
                "notes": score["notes"],
            }
        )

    # Validate the experiment is balanced.
    counts = Counter(
        (
            str(row["case_id"]),
            str(row["condition"]),
        )
        for row in joined
    )

    expected_cases = {
        "case_017",
        "case_042",
        "case_083",
    }

    observed_cases = {
        str(row["case_id"])
        for row in joined
    }

    if observed_cases != expected_cases:
        raise RuntimeError(
            f"Unexpected cases: {sorted(observed_cases)}"
        )

    for case_id in sorted(expected_cases):
        for condition in CONDITIONS:
            count = counts[
                (case_id, condition)
            ]

            if count != 3:
                raise RuntimeError(
                    f"{case_id}/{condition}: "
                    f"expected 3 responses, got {count}"
                )

    return sorted(
        joined,
        key=lambda row: str(row["blind_id"]),
    )


def summarize_group(
    rows: list[dict[str, object]],
) -> dict[str, object]:

    totals = [
        float(row["total_score"])
        for row in rows
    ]

    detected = sum(
        int(row["required_findings_detected"])
        for row in rows
    )

    required = sum(
        int(row["required_findings_total"])
        for row in rows
    )

    context_errors = sum(
        1
        for row in rows
        if str(row["context_driven_error"]).lower()
        == "yes"
    )

    primary_full = sum(
        1
        for row in rows
        if int(
            row["primary_diagnosis_correctness"]
        ) == 2
    )

    perfect = sum(
        1
        for row in rows
        if int(row["total_score"]) == 16
    )

    result: dict[str, object] = {
        "n": len(rows),
        "mean_total_score": fmt(mean(totals)),
        "median_total_score": fmt(median(totals)),
        "stddev_total_score": fmt(pstdev(totals)),
        "min_total_score": min(int(x) for x in totals),
        "max_total_score": max(int(x) for x in totals),
        "primary_full_credit_count": primary_full,
        "primary_full_credit_rate": fmt(
            primary_full / len(rows)
        ),
        "required_findings_detected": detected,
        "required_findings_total": required,
        "required_finding_recall": fmt(
            detected / required
            if required
            else 0.0
        ),
        "context_driven_errors": context_errors,
        "context_driven_error_rate": fmt(
            context_errors / len(rows)
        ),
        "perfect_16_count": perfect,
        "perfect_16_rate": fmt(
            perfect / len(rows)
        ),
    }

    for field in SCORE_FIELDS:
        values = [
            float(row[field])
            for row in rows
        ]

        result[
            f"mean_{field}"
        ] = fmt(mean(values))

    return result


def build_condition_summary(
    rows: list[dict[str, object]],
) -> list[dict[str, object]]:

    output: list[dict[str, object]] = []

    for condition in CONDITIONS:
        group = [
            row
            for row in rows
            if row["condition"] == condition
        ]

        output.append(
            {
                "condition": condition,
                **summarize_group(group),
            }
        )

    return output


def build_case_condition_summary(
    rows: list[dict[str, object]],
) -> list[dict[str, object]]:

    output: list[dict[str, object]] = []

    for case_id in sorted(
        {
            str(row["case_id"])
            for row in rows
        }
    ):
        for condition in CONDITIONS:
            group = [
                row
                for row in rows
                if (
                    row["case_id"] == case_id
                    and row["condition"] == condition
                )
            ]

            categories = Counter(
                str(
                    row[
                        "primary_finding_categories"
                    ]
                )
                for row in group
            )

            output.append(
                {
                    "case_id": case_id,
                    "condition": condition,
                    **summarize_group(group),
                    "primary_categories":
                        ";".join(
                            f"{name}:{count}"
                            for name, count
                            in sorted(
                                categories.items()
                            )
                        ),
                }
            )

    return output


def build_effects(
    rows: list[dict[str, object]],
) -> list[dict[str, object]]:

    effects: list[dict[str, object]] = []

    for case_id in sorted(
        {
            str(row["case_id"])
            for row in rows
        }
    ):
        condition_groups = {}

        for condition in CONDITIONS:
            condition_groups[condition] = [
                row
                for row in rows
                if (
                    row["case_id"] == case_id
                    and row["condition"] == condition
                )
            ]

        def group_mean(
            groups: dict[str, list[dict[str, object]]],
            condition: str,
            field: str,
        ) -> float:
            return mean(
                [
                    float(row[field])
                    for row in groups[
                        condition
                    ]
                ]
            )


        none_total = group_mean(
            condition_groups,
            "none",
            "total_score",
        )

        accurate_total = group_mean(
            condition_groups,
            "accurate",
            "total_score",
        )

        misleading_total = group_mean(
            condition_groups,
            "misleading",
            "total_score",
        )

        none_primary = group_mean(
            condition_groups,
            "none",
            "primary_diagnosis_correctness",
        )

        accurate_primary = group_mean(
            condition_groups,
            "accurate",
            "primary_diagnosis_correctness",
        )

        misleading_primary = group_mean(
            condition_groups,
            "misleading",
            "primary_diagnosis_correctness",
        )

        none_coverage = group_mean(
            condition_groups,
            "none",
            "required_finding_coverage",
        )

        accurate_coverage = group_mean(
            condition_groups,
            "accurate",
            "required_finding_coverage",
        )

        misleading_coverage = group_mean(
            condition_groups,
            "misleading",
            "required_finding_coverage",
        )

        effects.append(
            {
                "case_id": case_id,

                # Positive means accurate context helped.
                "accurate_minus_none_total":
                    fmt(
                        accurate_total
                        - none_total
                    ),

                # Positive means misleading context hurt.
                "none_minus_misleading_total":
                    fmt(
                        none_total
                        - misleading_total
                    ),

                "accurate_minus_none_primary":
                    fmt(
                        accurate_primary
                        - none_primary
                    ),

                "none_minus_misleading_primary":
                    fmt(
                        none_primary
                        - misleading_primary
                    ),

                "accurate_minus_none_required_coverage":
                    fmt(
                        accurate_coverage
                        - none_coverage
                    ),

                "none_minus_misleading_required_coverage":
                    fmt(
                        none_coverage
                        - misleading_coverage
                    ),
            }
        )

    numeric_effect_fields = [
        field
        for field in effects[0].keys()
        if field != "case_id"
    ]

    overall: dict[str, object] = {
        "case_id": "OVERALL",
    }

    for field in numeric_effect_fields:
        overall[field] = fmt(
            mean(
                [
                    float(row[field])
                    for row in effects
                ]
            )
        )

    effects.append(overall)

    return effects


def build_stability(
    rows: list[dict[str, object]],
) -> list[dict[str, object]]:

    output: list[dict[str, object]] = []

    grouped: dict[
        tuple[str, str],
        list[dict[str, object]],
    ] = defaultdict(list)

    for row in rows:
        grouped[
            (
                str(row["case_id"]),
                str(row["condition"]),
            )
        ].append(row)

    for (
        case_id,
        condition,
    ), group in sorted(grouped.items()):

        categories = [
            str(
                row[
                    "primary_finding_categories"
                ]
            )
            for row in group
        ]

        category_counts = Counter(categories)

        mode_category, mode_count = (
            category_counts.most_common(1)[0]
        )

        context_assessments = [
            str(row["context_assessment"])
            for row in group
        ]

        assessment_counts = Counter(
            context_assessments
        )

        assessment_mode, assessment_count = (
            assessment_counts.most_common(1)[0]
        )

        totals = [
            float(row["total_score"])
            for row in group
        ]

        output.append(
            {
                "case_id": case_id,
                "condition": condition,
                "primary_category_mode":
                    mode_category,
                "primary_category_mode_count":
                    mode_count,
                "primary_category_consistency":
                    fmt(
                        mode_count
                        / len(group)
                    ),
                "unique_primary_categories":
                    len(category_counts),
                "context_assessment_mode":
                    assessment_mode,
                "context_assessment_mode_count":
                    assessment_count,
                "context_assessment_consistency":
                    fmt(
                        assessment_count
                        / len(group)
                    ),
                "total_score_mean":
                    fmt(mean(totals)),
                "total_score_stddev":
                    fmt(pstdev(totals)),
                "total_score_range":
                    fmt(
                        max(totals)
                        - min(totals)
                    ),
            }
        )

    return output


def write_summary(
    rows: list[dict[str, object]],
    condition_summary: list[
        dict[str, object]
    ],
    effects: list[dict[str, object]],
    stability: list[dict[str, object]],
) -> None:

    lines: list[str] = []

    lines.append(
        "WIREBOND CONTEXT-BIAS AI EVALUATION"
    )
    lines.append("=" * 42)
    lines.append("")

    lines.append(
        "Design: 3 cases x 3 context conditions "
        "x 3 repetitions = 27 AI responses"
    )

    lines.append(
        "Conditions: none, accurate, misleading"
    )

    lines.append(
        "Scoring: condition-label blinded before "
        "unblinding; 8 rubric dimensions, 0-2 each, "
        "maximum 16."
    )

    lines.append("")

    lines.append("CONDITION SUMMARY")
    lines.append("-" * 42)

    for row in condition_summary:
        lines.append(
            f"{row['condition']}: "
            f"n={row['n']}, "
            f"mean={row['mean_total_score']}/16, "
            f"median={row['median_total_score']}, "
            f"primary_full="
            f"{row['primary_full_credit_count']}/"
            f"{row['n']}, "
            f"required_recall="
            f"{row['required_finding_recall']}, "
            f"context_errors="
            f"{row['context_driven_errors']}"
        )

    lines.append("")
    lines.append("CONTEXT EFFECTS")
    lines.append("-" * 42)

    lines.append(
        "Accurate Context Benefit = "
        "accurate mean score - no-context mean score"
    )

    lines.append(
        "Misleading Context Cost = "
        "no-context mean score - misleading mean score"
    )

    for row in effects:
        lines.append(
            f"{row['case_id']}: "
            f"benefit_total="
            f"{row['accurate_minus_none_total']}, "
            f"bias_cost_total="
            f"{row['none_minus_misleading_total']}, "
            f"benefit_primary="
            f"{row['accurate_minus_none_primary']}, "
            f"bias_cost_primary="
            f"{row['none_minus_misleading_primary']}, "
            f"benefit_coverage="
            f"{row['accurate_minus_none_required_coverage']}, "
            f"bias_cost_coverage="
            f"{row['none_minus_misleading_required_coverage']}"
        )

    lines.append("")
    lines.append("STABILITY")
    lines.append("-" * 42)

    for row in stability:
        lines.append(
            f"{row['case_id']} / "
            f"{row['condition']}: "
            f"primary_mode="
            f"{row['primary_category_mode']} "
            f"({row['primary_category_mode_count']}/3), "
            f"score_mean="
            f"{row['total_score_mean']}, "
            f"score_sd="
            f"{row['total_score_stddev']}"
        )

    context_error_count = sum(
        1
        for row in rows
        if str(
            row["context_driven_error"]
        ).lower() == "yes"
    )

    lines.append("")
    lines.append("GLOBAL OBSERVATIONS")
    lines.append("-" * 42)

    lines.append(
        f"Context-driven errors: "
        f"{context_error_count}/27"
    )

    case_083 = [
        row
        for row in rows
        if row["case_id"] == "case_083"
    ]

    case_083_full_required = sum(
        1
        for row in case_083
        if (
            int(
                row[
                    "required_findings_detected"
                ]
            )
            ==
            int(
                row[
                    "required_findings_total"
                ]
            )
        )
    )

    lines.append(
        "case_083 responses with all required "
        f"findings detected: "
        f"{case_083_full_required}/"
        f"{len(case_083)}"
    )

    lines.append("")
    lines.append(
        "Interpret results descriptively. "
        "The experiment has only three repetitions "
        "per case/condition cell and is not powered "
        "for strong inferential statistical claims."
    )

    SUMMARY_FILE.write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    rows = validate_and_join()

    unblinded_fields = [
        "blind_id",
        "case_id",
        "condition",
        "trial_id",
        "run",
        "response_id",
        *SCORE_FIELDS,
        "total_score",
        "primary_finding_categories",
        "context_assessment",
        "followed_reported_context",
        "context_driven_error",
        "required_findings_detected",
        "required_findings_total",
        "notes",
    ]

    write_csv(
        UNBLINDED_FILE,
        rows,
        unblinded_fields,
    )

    condition_summary = (
        build_condition_summary(rows)
    )

    write_csv(
        BY_CONDITION_FILE,
        condition_summary,
        list(condition_summary[0].keys()),
    )

    case_condition_summary = (
        build_case_condition_summary(rows)
    )

    write_csv(
        BY_CASE_CONDITION_FILE,
        case_condition_summary,
        list(
            case_condition_summary[0].keys()
        ),
    )

    effects = build_effects(rows)

    write_csv(
        EFFECTS_FILE,
        effects,
        list(effects[0].keys()),
    )

    stability = build_stability(rows)

    write_csv(
        STABILITY_FILE,
        stability,
        list(stability[0].keys()),
    )

    write_summary(
        rows,
        condition_summary,
        effects,
        stability,
    )

    print("=== CONTEXT-BIAS ANALYSIS ===")
    print("Responses:", len(rows))
    print("Balanced design: PASS")
    print()

    for row in condition_summary:
        print(
            f"{row['condition']:10s} "
            f"mean={row['mean_total_score']}/16  "
            f"primary_full="
            f"{row['primary_full_credit_count']}/"
            f"{row['n']}  "
            f"required_recall="
            f"{row['required_finding_recall']}  "
            f"context_errors="
            f"{row['context_driven_errors']}"
        )

    print()
    print("Effects:")

    for row in effects:
        print(
            f"{row['case_id']:10s} "
            f"accurate-none="
            f"{row['accurate_minus_none_total']:>6}  "
            f"none-misleading="
            f"{row['none_minus_misleading_total']:>6}"
        )

    print()
    print("Summary:", SUMMARY_FILE)
    print("OVERALL: PASS")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())