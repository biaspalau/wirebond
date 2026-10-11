"""Evaluate WireBond deterministic findings against scenario ground truth.

This evaluator measures two different properties:

1. Ranking quality
   - Is the primary expected finding ranked first?
   - Is it present in the first two findings?

2. Multi-label diagnostic quality
   - Did WireBond identify all required findings?
   - Did WireBond generate unexpected findings?
   - Did WireBond generate valid allowed-secondary findings?

These measurements are intentionally separate.

A mixed scenario such as:

    loss + delay

may correctly produce both:

    packet_disappearance
    latency

even if one of them is not ranked first.

Some configured impairments may also produce additional observable effects.

For example, jitter may produce measurable payload reordering. If reordering
is listed as an allowed secondary finding for that scenario, detecting it is
treated as neutral:

    - it does not increase true positives;
    - it does not increase false positives;
    - it does not increase false negatives.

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

    # Required findings.
    expected: frozenset[str]

    # Findings that are legitimate but not required.
    allowed: frozenset[str]

    # All categories predicted by WireBond.
    predicted: frozenset[str]

    # Predictions in WireBond score/ranking order.
    ranked_predictions: tuple[str, ...]

    primary_expected: str

    top1_correct: bool
    top2_correct: bool

    true_positives: int
    false_positives: int
    false_negatives: int

    # Allowed-secondary findings actually observed.
    neutral_findings: frozenset[str]

    # Predicted findings not required or allowed.
    unexpected_findings: frozenset[str]

    precision: float
    recall: float
    f1: float

    # True when:
    #
    # 1. every required finding was detected; and
    # 2. every prediction was either required or explicitly allowed.
    #
    # An allowed-secondary observation therefore does not prevent an
    # otherwise acceptable set match.
    exact_set_match: bool


def load_report(
    path: Path,
) -> dict:
    """Load one WireBond JSON investigation report."""

    return json.loads(
        path.read_text(
            encoding="utf-8",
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
            [],
        )
    ]


def expected_categories(
    scenario: ScenarioGroundTruth,
) -> frozenset[str]:
    """Return the set of findings required for a scenario."""

    return frozenset(
        scenario.required_findings
    )


def allowed_categories(
    scenario: ScenarioGroundTruth,
) -> frozenset[str]:
    """Return legitimate secondary findings that are not required."""

    return frozenset(
        scenario.allowed_findings
    )


def safe_divide(
    numerator: int,
    denominator: int,
) -> float:
    """Return a safe ratio."""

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
    """Evaluate one WireBond report against scenario ground truth.

    Required findings contribute to TP/FN.

    Allowed-secondary findings are neutral.

    Any prediction that is neither required nor allowed contributes to FP.
    """

    ranked = finding_categories(
        report
    )

    predicted = frozenset(
        ranked
    )

    expected = expected_categories(
        scenario
    )

    allowed = allowed_categories(
        scenario
    )

    # ------------------------------------------------------------
    # Ground-truth sanity check
    # ------------------------------------------------------------
    #
    # A finding should not simultaneously be required and merely allowed.
    # That would make the interpretation of the scenario ambiguous.

    overlap = (
        expected
        & allowed
    )

    if overlap:
        overlap_text = ", ".join(
            sorted(
                overlap
            )
        )

        raise ValueError(
            f"{scenario.scenario_id}: "
            "findings cannot be both required and allowed: "
            f"{overlap_text}"
        )

    # ------------------------------------------------------------
    # Ranking metrics
    # ------------------------------------------------------------
    #
    # Top-1 and Top-2 continue to use the primary required finding.
    #
    # Allowed-secondary findings do not change the ranking target.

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
    #
    # Required predicted:
    #
    #     true positive
    #
    # Required not predicted:
    #
    #     false negative
    #
    # Allowed predicted:
    #
    #     neutral
    #
    # Predicted but neither required nor allowed:
    #
    #     false positive

    true_positive_set = (
        expected
        & predicted
    )

    neutral_set = (
        allowed
        & predicted
    )

    false_positive_set = (
        predicted
        - expected
        - allowed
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

    # ------------------------------------------------------------
    # Acceptable set match
    # ------------------------------------------------------------
    #
    # This remains named exact_set_match for compatibility with the
    # existing output, but now means:
    #
    # - all required findings are present;
    # - no unexpected finding is present.
    #
    # Zero or more allowed-secondary findings may also be present.

    exact_set_match = (
        not false_negative_set
        and not false_positive_set
    )

    return ScenarioEvaluation(
        scenario_id=(
            scenario.scenario_id
        ),

        expected=expected,
        allowed=allowed,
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

        neutral_findings=frozenset(
            neutral_set
        ),

        unexpected_findings=frozenset(
            false_positive_set
        ),

        precision=precision,
        recall=recall,
        f1=f1,

        exact_set_match=(
            exact_set_match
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

    # Allowed observations are counted separately so we can report
    # how frequently legitimate secondary effects occur without
    # changing precision or recall.

    total_neutral = 0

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

        total_neutral += len(
            result.neutral_findings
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
            f"  required: "
            f"{sorted(result.expected)}"
        )

        print(
            f"  allowed: "
            f"{sorted(result.allowed)}"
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

        if result.neutral_findings:
            print(
                "  allowed observed: "
                f"{sorted(result.neutral_findings)}"
            )

        if result.unexpected_findings:
            print(
                "  unexpected: "
                f"{sorted(result.unexpected_findings)}"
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
            f"  acceptable set match: "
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
        "Acceptable-set accuracy: "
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
    # All required/unexpected finding decisions across all scenarios
    # are pooled. Allowed-secondary findings are neutral and excluded
    # from TP/FP/FN.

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
        f"  Allowed-secondary observations: "
        f"{total_neutral}"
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
