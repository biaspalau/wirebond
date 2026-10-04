"""Evaluate WireBond deterministic findings against scenario ground truth.

This evaluator measures two different properties:

1. Ranking quality
   - Is the primary expected finding ranked first?
   - Is it present in the first two findings?

2. Multi-label diagnostic quality
   - Did WireBond identify all expected findings?
   - Did WireBond generate extra findings that were not expected?

These measurements are intentionally separate.

A mixed scenario such as:

    loss + delay

may correctly produce both:

    packet_disappearance
    latency

even if one of them is not ranked first.

Therefore Top-1 accuracy alone is not sufficient for evaluating WireBond.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from ground_truth import (
    ScenarioGroundTruth,
    load_ground_truth,
)


@dataclass(frozen=True)
class ScenarioEvaluation:
    """Evaluation measurements for one scenario."""

    scenario_id: str

    expected: frozenset[str]
    predicted: frozenset[str]

    ranked_predictions: tuple[str, ...]

    primary_expected: str

    top1_correct: bool
    top2_correct: bool

    true_positives: int
    false_positives: int
    false_negatives: int

    precision: float
    recall: float
    f1: float

    exact_set_match: bool


def load_report(
    path: Path,
) -> dict:
    """Load one WireBond JSON investigation report."""

    return json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )


def finding_categories(
    report: dict,
) -> list[str]:
    """Return finding categories in WireBond ranking order.

    Example:

        [
            "latency",
            "packet_disappearance",
        ]

    The order matters for Top-1 and Top-2 evaluation.
    """

    return [
        finding["category"]
        for finding in report.get(
            "findings",
            []
        )
    ]


def expected_categories(
    scenario: ScenarioGroundTruth,
) -> frozenset[str]:
    """Build the expected multi-label finding set.

    The existing scenarios.csv already contains:

        primary_expected_finding
        secondary_expected_finding

    We combine those fields into one expected set.

    Example:

        primary = latency
        secondary = packet_disappearance

    becomes:

        {
            "latency",
            "packet_disappearance",
        }
    """

    expected = {
        scenario.primary_expected_finding
    }

    if (
        scenario.secondary_expected_finding
        is not None
    ):
        expected.add(
            scenario.secondary_expected_finding
        )

    return frozenset(
        expected
    )


def safe_divide(
    numerator: int,
    denominator: int,
) -> float:
    """Return a safe ratio.

    Zero denominators should not occur for normal scenario evaluation,
    but returning 0.0 keeps the evaluator robust to malformed or empty
    result sets.
    """

    if denominator == 0:
        return 0.0

    return (
        numerator
        / denominator
    )


def calculate_f1(
    precision: float,
    recall: float,
) -> float:
    """Calculate F1 from precision and recall."""

    if (
        precision + recall
        == 0
    ):
        return 0.0

    return (
        2
        * precision
        * recall
        / (
            precision
            + recall
        )
    )


def evaluate_scenario(
    scenario: ScenarioGroundTruth,
    report: dict,
) -> ScenarioEvaluation:
    """Evaluate one WireBond report against expected findings."""

    ranked = finding_categories(
        report
    )

    predicted = frozenset(
        ranked
    )

    expected = expected_categories(
        scenario
    )

    # ------------------------------------------------------------
    # Ranking metrics
    # ------------------------------------------------------------
    #
    # Top-1 and Top-2 continue to use the primary expected finding.
    #
    # This lets us separately evaluate ranking quality even when a
    # scenario legitimately contains multiple expected findings.

    primary = (
        scenario.primary_expected_finding
    )

    top1_correct = (
        len(ranked) >= 1
        and ranked[0] == primary
    )

    top2_correct = (
        primary
        in ranked[:2]
    )

    # ------------------------------------------------------------
    # Multi-label classification
    # ------------------------------------------------------------

    true_positive_set = (
        expected
        & predicted
    )

    false_positive_set = (
        predicted
        - expected
    )

    false_negative_set = (
        expected
        - predicted
    )

    tp = len(
        true_positive_set
    )

    fp = len(
        false_positive_set
    )

    fn = len(
        false_negative_set
    )

    precision = safe_divide(
        tp,
        tp + fp,
    )

    recall = safe_divide(
        tp,
        tp + fn,
    )

    f1 = calculate_f1(
        precision,
        recall,
    )

    return ScenarioEvaluation(
        scenario_id=(
            scenario.scenario_id
        ),
        expected=expected,
        predicted=predicted,
        ranked_predictions=tuple(
            ranked
        ),
        primary_expected=primary,
        top1_correct=top1_correct,
        top2_correct=top2_correct,
        true_positives=tp,
        false_positives=fp,
        false_negatives=fn,
        precision=precision,
        recall=recall,
        f1=f1,
        exact_set_match=(
            expected
            == predicted
        ),
    )


def main() -> int:
    """Run deterministic findings evaluation."""

    parser = argparse.ArgumentParser(
        description=(
            "Compare WireBond findings against "
            "controlled scenario ground truth."
        )
    )

    parser.add_argument(
        "--scenarios",
        type=Path,
        default=Path(
            "evaluation/scenarios.csv"
        ),
    )

    parser.add_argument(
        "--reports-dir",
        type=Path,
        default=Path(
            "evaluation/reports"
        ),
    )

    args = parser.parse_args()

    scenarios = load_ground_truth(
        args.scenarios
    )

    evaluations: list[
        ScenarioEvaluation
    ] = []

    # Aggregate confusion counts allow us to calculate
    # micro-averaged precision/recall/F1.
    total_tp = 0
    total_fp = 0
    total_fn = 0

    top1_correct_count = 0
    top2_correct_count = 0
    exact_match_count = 0

    for scenario in scenarios:
        report_path = (
            args.reports_dir
            / (
                f"{scenario.scenario_id}"
                ".json"
            )
        )

        if not report_path.exists():
            print(
                f"[SKIP] "
                f"{scenario.scenario_id}: "
                f"no report"
            )

            continue

        report = load_report(
            report_path
        )

        result = evaluate_scenario(
            scenario,
            report,
        )

        evaluations.append(
            result
        )

        total_tp += (
            result.true_positives
        )

        total_fp += (
            result.false_positives
        )

        total_fn += (
            result.false_negatives
        )

        if result.top1_correct:
            top1_correct_count += 1

        if result.top2_correct:
            top2_correct_count += 1

        if result.exact_set_match:
            exact_match_count += 1

        print()
        print(
            result.scenario_id
        )

        print(
            f"  expected: "
            f"{sorted(result.expected)}"
        )

        print(
            f"  predicted: "
            f"{list(result.ranked_predictions)}"
        )

        print(
            f"  primary expected: "
            f"{result.primary_expected}"
        )

        print(
            f"  top1: "
            f"{result.top1_correct}"
        )

        print(
            f"  top2: "
            f"{result.top2_correct}"
        )

        print(
            f"  TP={result.true_positives} "
            f"FP={result.false_positives} "
            f"FN={result.false_negatives}"
        )

        print(
            f"  precision="
            f"{result.precision:.3f}"
        )

        print(
            f"  recall="
            f"{result.recall:.3f}"
        )

        print(
            f"  F1="
            f"{result.f1:.3f}"
        )

        print(
            f"  exact set match: "
            f"{result.exact_set_match}"
        )

    total = len(
        evaluations
    )

    print()
    print("=" * 72)
    print("Aggregate Evaluation")
    print("=" * 72)

    if total == 0:
        print(
            "No reports were evaluated."
        )

        return 0

    # ------------------------------------------------------------
    # Ranking metrics
    # ------------------------------------------------------------

    print(
        f"Evaluated scenarios: "
        f"{total}"
    )

    print(
        "Top-1 accuracy: "
        f"{top1_correct_count}/{total} "
        f"("
        f"{top1_correct_count / total:.2%}"
        f")"
    )

    print(
        "Top-2 accuracy: "
        f"{top2_correct_count}/{total} "
        f"("
        f"{top2_correct_count / total:.2%}"
        f")"
    )

    print(
        "Exact-set accuracy: "
        f"{exact_match_count}/{total} "
        f"("
        f"{exact_match_count / total:.2%}"
        f")"
    )

    # ------------------------------------------------------------
    # Macro averages
    # ------------------------------------------------------------
    #
    # Every scenario receives equal weight.

    macro_precision = sum(
        result.precision
        for result in evaluations
    ) / total

    macro_recall = sum(
        result.recall
        for result in evaluations
    ) / total

    macro_f1 = sum(
        result.f1
        for result in evaluations
    ) / total

    print()
    print("Macro averages")

    print(
        f"  Precision: "
        f"{macro_precision:.3f}"
    )

    print(
        f"  Recall:    "
        f"{macro_recall:.3f}"
    )

    print(
        f"  F1:        "
        f"{macro_f1:.3f}"
    )

    # ------------------------------------------------------------
    # Micro averages
    # ------------------------------------------------------------
    #
    # All finding decisions across all scenarios are pooled.

    micro_precision = safe_divide(
        total_tp,
        total_tp + total_fp,
    )

    micro_recall = safe_divide(
        total_tp,
        total_tp + total_fn,
    )

    micro_f1 = calculate_f1(
        micro_precision,
        micro_recall,
    )

    print()
    print("Micro averages")

    print(
        f"  TP={total_tp} "
        f"FP={total_fp} "
        f"FN={total_fn}"
    )

    print(
        f"  Precision: "
        f"{micro_precision:.3f}"
    )

    print(
        f"  Recall:    "
        f"{micro_recall:.3f}"
    )

    print(
        f"  F1:        "
        f"{micro_f1:.3f}"
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
