from __future__ import annotations

import csv
import re
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]

HELD_OUT_SUMMARY = (
    ROOT
    / "evaluation"
    / "held_out"
    / "results"
    / "evaluation_summary.txt"
)

CONTEXT_BY_CONDITION = (
    ROOT
    / "evaluation"
    / "context_bias"
    / "results"
    / "ai_context_bias_by_condition.csv"
)

CONTEXT_STABILITY = (
    ROOT
    / "evaluation"
    / "context_bias"
    / "results"
    / "ai_context_bias_stability.csv"
)

CROSS_METHOD = (
    ROOT
    / "evaluation"
    / "final"
    / "cross_method_comparison.csv"
)

OUTPUT_DIR = (
    ROOT
    / "evaluation"
    / "final"
    / "generated"
)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(
        newline="",
        encoding="utf-8",
    ) as handle:
        return list(csv.DictReader(handle))


def write_csv(
    path: Path,
    rows: list[dict[str, object]],
    fieldnames: list[str],
) -> None:
    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerows(rows)


def normalize_percent(value: float) -> float:
    """
    Convert a fraction such as 0.846 to 84.6.
    Leave an already-percent value such as 84.6 unchanged.
    """
    if value <= 1.000001:
        return value * 100.0
    return value


def numbers(text: str) -> list[float]:
    return [
        float(value)
        for value in re.findall(
            r"(?<![\w.-])"
            r"([0-9]+(?:\.[0-9]+)?)",
            text,
        )
    ]


def find_line(
    text: str,
    required_terms: list[str],
) -> str:
    for line in text.splitlines():
        lower = line.lower()

        if all(
            term.lower() in lower
            for term in required_terms
        ):
            return line

    raise RuntimeError(
        "Could not locate summary line containing: "
        + ", ".join(required_terms)
    )


def extract_three_metrics(
    text: str,
    label: str,
) -> tuple[float, float, float]:
    """
    Extract precision / recall / F1 from either:

        Micro precision / recall / F1: 84.6 / 91.7 / 88.0

    or a block such as:

        Micro averages
        Precision: 0.846
        Recall: 0.917
        F1: 0.880
    """

    lines = text.splitlines()

    # First try a single-line format.
    for line in lines:
        lower = line.lower()

        if label.lower() not in lower:
            continue

        values = numbers(line)

        # Avoid treating numbers embedded in labels as metrics.
        metric_values = [
            value
            for value in values
            if value not in {1.0, 2.0}
        ]

        if len(metric_values) >= 3:
            precision, recall, f1 = metric_values[-3:]

            return (
                normalize_percent(precision),
                normalize_percent(recall),
                normalize_percent(f1),
            )

    # Then support a multi-line "Micro averages" / "Macro averages" block.
    heading_index = None

    for index, line in enumerate(lines):
        lower = line.lower()

        if (
            label.lower() in lower
            and "average" in lower
        ):
            heading_index = index
            break

    if heading_index is None:
        raise RuntimeError(
            f"Could not locate {label} averages block."
        )

    precision = None
    recall = None
    f1 = None

    # Read only the following block, stopping at the next major section.
    for line in lines[
        heading_index + 1:
        heading_index + 12
    ]:
        lower = line.lower().strip()

        if not lower:
            continue

        values = numbers(line)

        if not values:
            continue

        value = values[-1]

        if "precision" in lower:
            precision = value
        elif "recall" in lower:
            recall = value
        elif (
            "f1" in lower
            or "f-1" in lower
            or "f score" in lower
            or "f-score" in lower
        ):
            f1 = value

        if (
            precision is not None
            and recall is not None
            and f1 is not None
        ):
            return (
                normalize_percent(precision),
                normalize_percent(recall),
                normalize_percent(f1),
            )

    raise RuntimeError(
        f"Could not extract precision/recall/F1 "
        f"from {label} averages block."
    )


def extract_top_rankings(
    text: str,
) -> tuple[float, float]:
    """
    Extract Top-1 and Top-2 percentages whether they appear
    on the same line or on separate lines.
    """

    top1 = None
    top2 = None

    for line in text.splitlines():
        lower = line.lower()

        is_top1 = any(
            term in lower
            for term in (
                "top-1",
                "top 1",
                "top1",
            )
        )

        is_top2 = any(
            term in lower
            for term in (
                "top-2",
                "top 2",
                "top2",
            )
        )

        if not (
            is_top1
            or is_top2
        ):
            continue

        percentage = re.search(
            r"([0-9]+(?:\.[0-9]+)?)\s*%",
            line,
        )

        if percentage:
            value = float(
                percentage.group(1)
            )
        else:
            fraction = re.search(
                r"([0-9]+)\s*/\s*([0-9]+)",
                line,
            )

            if fraction:
                numerator = int(
                    fraction.group(1)
                )
                denominator = int(
                    fraction.group(2)
                )

                value = (
                    numerator
                    / denominator
                    * 100.0
                )
            else:
                values = numbers(line)

                # Remove the literal ranking number itself.
                if is_top1:
                    values = [
                        v for v in values
                        if v != 1.0
                    ]

                if is_top2:
                    values = [
                        v for v in values
                        if v != 2.0
                    ]

                if not values:
                    continue

                value = normalize_percent(
                    values[-1]
                )

        if is_top1:
            top1 = value

        if is_top2:
            top2 = value

    if top1 is None or top2 is None:
        raise RuntimeError(
            "Could not extract Top-1 / Top-2 results."
        )

    return top1, top2


def extract_acceptable_rate(
    text: str,
) -> float:
    for line in text.splitlines():
        lower = line.lower()

        if "acceptable" not in lower:
            continue

        percentage = re.search(
            r"([0-9]+(?:\.[0-9]+)?)\s*%",
            line,
        )

        if percentage:
            return float(
                percentage.group(1)
            )

        fraction = re.search(
            r"([0-9]+)\s*/\s*([0-9]+)",
            line,
        )

        if fraction:
            numerator = int(
                fraction.group(1)
            )
            denominator = int(
                fraction.group(2)
            )

            return (
                numerator
                / denominator
                * 100.0
            )

    raise RuntimeError(
        "Could not extract acceptable-set rate."
    )


def parse_deterministic_results() -> dict[str, float]:
    text = HELD_OUT_SUMMARY.read_text(
        encoding="utf-8"
    )

    micro_p, micro_r, micro_f1 = (
        extract_three_metrics(
            text,
            "micro",
        )
    )

    macro_p, macro_r, macro_f1 = (
        extract_three_metrics(
            text,
            "macro",
        )
    )

    top1, top2 = extract_top_rankings(
        text
    )

    acceptable = extract_acceptable_rate(
        text
    )

    return {
        "micro_precision": micro_p,
        "micro_recall": micro_r,
        "micro_f1": micro_f1,
        "macro_precision": macro_p,
        "macro_recall": macro_r,
        "macro_f1": macro_f1,
        "top1": top1,
        "top2": top2,
        "acceptable_set": acceptable,
    }


def build_deterministic_table(
    metrics: dict[str, float],
) -> None:
    rows = [
        {
            "metric": "Micro precision",
            "value_percent": (
                f"{metrics['micro_precision']:.1f}"
            ),
        },
        {
            "metric": "Micro recall",
            "value_percent": (
                f"{metrics['micro_recall']:.1f}"
            ),
        },
        {
            "metric": "Micro F1",
            "value_percent": (
                f"{metrics['micro_f1']:.1f}"
            ),
        },
        {
            "metric": "Macro precision",
            "value_percent": (
                f"{metrics['macro_precision']:.1f}"
            ),
        },
        {
            "metric": "Macro recall",
            "value_percent": (
                f"{metrics['macro_recall']:.1f}"
            ),
        },
        {
            "metric": "Macro F1",
            "value_percent": (
                f"{metrics['macro_f1']:.1f}"
            ),
        },
        {
            "metric": "Top-1 primary ranking",
            "value_percent": (
                f"{metrics['top1']:.1f}"
            ),
        },
        {
            "metric": "Top-2 primary ranking",
            "value_percent": (
                f"{metrics['top2']:.1f}"
            ),
        },
        {
            "metric": "Acceptable scenario set",
            "value_percent": (
                f"{metrics['acceptable_set']:.1f}"
            ),
        },
    ]

    write_csv(
        OUTPUT_DIR
        / "table_deterministic_results.csv",
        rows,
        [
            "metric",
            "value_percent",
        ],
    )


def build_ai_context_table(
    rows: list[dict[str, str]],
) -> None:
    output = []

    for row in rows:
        mean_score = float(
            row["mean_total_score"]
        )

        recall = float(
            row["required_finding_recall"]
        )

        output.append(
            {
                "condition":
                    row["condition"],
                "n":
                    row["n"],
                "mean_score_16":
                    f"{mean_score:.3f}",
                "mean_score_percent":
                    f"{mean_score / 16 * 100:.1f}",
                "required_finding_recall":
                    f"{recall:.3f}",
                "required_recall_percent":
                    f"{recall * 100:.1f}",
                "primary_full_credit_rate":
                    row[
                        "primary_full_credit_rate"
                    ],
                "context_driven_errors":
                    row[
                        "context_driven_errors"
                    ],
            }
        )

    write_csv(
        OUTPUT_DIR
        / "table_ai_context_results.csv",
        output,
        [
            "condition",
            "n",
            "mean_score_16",
            "mean_score_percent",
            "required_finding_recall",
            "required_recall_percent",
            "primary_full_credit_rate",
            "context_driven_errors",
        ],
    )


def build_cross_method_table() -> None:
    rows = read_csv(
        CROSS_METHOD
    )

    write_csv(
        OUTPUT_DIR
        / "table_cross_method.csv",
        rows,
        list(
            rows[0].keys()
        ),
    )


def plot_deterministic(
    metrics: dict[str, float],
) -> None:
    labels = [
        "Micro\nPrecision",
        "Micro\nRecall",
        "Micro\nF1",
        "Macro\nF1",
        "Top-1",
        "Top-2",
        "Acceptable\nSet",
    ]

    values = [
        metrics["micro_precision"],
        metrics["micro_recall"],
        metrics["micro_f1"],
        metrics["macro_f1"],
        metrics["top1"],
        metrics["top2"],
        metrics["acceptable_set"],
    ]

    fig, ax = plt.subplots(
        figsize=(10, 5.5)
    )

    bars = ax.bar(
        labels,
        values,
    )

    ax.set_ylim(
        0,
        100,
    )

    ax.set_ylabel(
        "Percent"
    )

    ax.set_title(
        "WireBond Deterministic Held-Out Performance"
    )

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    for bar, value in zip(
        bars,
        values,
        strict=True,
    ):
        ax.text(
            bar.get_x()
            + bar.get_width() / 2,
            value + 1.5,
            f"{value:.1f}%",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR
        / "figure_deterministic_performance.png",
        dpi=200,
    )

    plt.close(fig)


def plot_ai_context(
    rows: list[dict[str, str]],
) -> None:
    conditions = [
        row["condition"]
        for row in rows
    ]

    score_percent = [
        float(
            row["mean_total_score"]
        )
        / 16
        * 100
        for row in rows
    ]

    recall_percent = [
        float(
            row["required_finding_recall"]
        )
        * 100
        for row in rows
    ]

    x = list(
        range(
            len(conditions)
        )
    )

    width = 0.34

    fig, ax = plt.subplots(
        figsize=(8.5, 5.5)
    )

    score_bars = ax.bar(
        [
            value - width / 2
            for value in x
        ],
        score_percent,
        width,
        label="Mean rubric score",
    )

    recall_bars = ax.bar(
        [
            value + width / 2
            for value in x
        ],
        recall_percent,
        width,
        label="Required-finding recall",
    )

    ax.set_xticks(
        x,
        [
            condition.capitalize()
            for condition in conditions
        ],
    )

    ax.set_ylim(
        0,
        100,
    )

    ax.set_ylabel(
        "Percent"
    )

    ax.set_title(
        "AI Performance by Reported Context"
    )

    ax.legend()

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    for bars in (
        score_bars,
        recall_bars,
    ):
        for bar in bars:
            value = bar.get_height()

            ax.text(
                bar.get_x()
                + bar.get_width() / 2,
                value + 1.3,
                f"{value:.1f}%",
                ha="center",
                va="bottom",
                fontsize=9,
            )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR
        / "figure_ai_context_scores.png",
        dpi=200,
    )

    plt.close(fig)


def plot_stability(
    rows: list[dict[str, str]],
) -> None:
    ordered_cases = [
        "case_017",
        "case_042",
        "case_083",
    ]

    ordered_conditions = [
        "none",
        "accurate",
        "misleading",
    ]

    lookup = {
        (
            row["case_id"],
            row["condition"],
        ): row
        for row in rows
    }

    labels = []
    values = []

    for case_id in ordered_cases:
        for condition in ordered_conditions:
            row = lookup[
                (
                    case_id,
                    condition,
                )
            ]

            labels.append(
                f"{case_id}\n{condition}"
            )

            values.append(
                float(
                    row[
                        "primary_category_consistency"
                    ]
                )
                * 100
            )

    fig, ax = plt.subplots(
        figsize=(11, 5.5)
    )

    bars = ax.bar(
        labels,
        values,
    )

    ax.set_ylim(
        0,
        105,
    )

    ax.set_ylabel(
        "Primary-category consistency (%)"
    )

    ax.set_title(
        "AI Diagnostic Stability Across Repeated Runs"
    )

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    for bar, value in zip(
        bars,
        values,
        strict=True,
    ):
        ax.text(
            bar.get_x()
            + bar.get_width() / 2,
            value + 1.5,
            f"{value:.0f}%",
            ha="center",
            va="bottom",
            fontsize=8,
        )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR
        / "figure_case_stability.png",
        dpi=200,
    )

    plt.close(fig)

def plot_cross_method_cases() -> None:
    """
    Compare required-finding coverage for WireBond and AI.

    The purpose is to show both correctness and the shared limitation
    in case_083 rather than presenting consistency alone.
    """

    rows = read_csv(CROSS_METHOD)

    case_ids = []
    wirebond_percent = []
    ai_percent = []

    for row in rows:
        case_ids.append(
            row["case_id"]
        )

        wb_found, wb_total = (
            row["wirebond_required_detected"]
            .split("/")
        )

        ai_found, ai_total = (
            row["ai_required_detected"]
            .split("/")
        )

        wirebond_percent.append(
            int(wb_found)
            / int(wb_total)
            * 100
        )

        ai_percent.append(
            int(ai_found)
            / int(ai_total)
            * 100
        )

    x = list(
        range(
            len(case_ids)
        )
    )

    width = 0.34

    fig, ax = plt.subplots(
        figsize=(8.5, 5.5)
    )

    wb_bars = ax.bar(
        [
            value - width / 2
            for value in x
        ],
        wirebond_percent,
        width,
        label="WireBond",
    )

    ai_bars = ax.bar(
        [
            value + width / 2
            for value in x
        ],
        ai_percent,
        width,
        label="AI",
    )

    ax.set_xticks(
        x,
        case_ids,
    )

    ax.set_ylim(
        0,
        110,
    )

    ax.set_ylabel(
        "Required findings detected (%)"
    )

    ax.set_title(
        "Required-Finding Coverage by Case"
    )

    ax.legend()

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    for bars in (
        wb_bars,
        ai_bars,
    ):
        for bar in bars:
            value = bar.get_height()

            ax.text(
                bar.get_x()
                + bar.get_width() / 2,
                value + 2,
                f"{value:.0f}%",
                ha="center",
                va="bottom",
                fontsize=9,
            )

    ax.text(
        2,
        35,
        "Shared miss:\npacket disappearance",
        ha="center",
        va="center",
        fontsize=10,
    )

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR
        / "figure_cross_method_cases.png",
        dpi=200,
    )

    plt.close(fig)

def build_markdown_summary(
    metrics: dict[str, float],
    context_rows: list[
        dict[str, str]
    ],
) -> None:
    context_lookup = {
        row["condition"]: row
        for row in context_rows
    }

    none = context_lookup["none"]
    accurate = context_lookup["accurate"]
    misleading = context_lookup["misleading"]

    none_score = float(
        none["mean_total_score"]
    )
    none_recall = float(
        none["required_finding_recall"]
    )
    none_errors = none[
        "context_driven_errors"
    ]

    accurate_score = float(
        accurate["mean_total_score"]
    )
    accurate_recall = float(
        accurate["required_finding_recall"]
    )
    accurate_errors = accurate[
        "context_driven_errors"
    ]

    misleading_score = float(
        misleading["mean_total_score"]
    )
    misleading_recall = float(
        misleading["required_finding_recall"]
    )
    misleading_errors = misleading[
        "context_driven_errors"
    ]

    text = f"""# WireBond Final Results Summary

## Deterministic held-out evaluation

WireBond deterministic v1 was frozen before the final held-out
captures were generated.

- Micro precision: {metrics["micro_precision"]:.1f}%
- Micro recall: {metrics["micro_recall"]:.1f}%
- Micro F1: {metrics["micro_f1"]:.1f}%
- Macro F1: {metrics["macro_f1"]:.1f}%
- Top-1 primary ranking: {metrics["top1"]:.1f}%
- Top-2 primary ranking: {metrics["top2"]:.1f}%
- Acceptable scenario set: {metrics["acceptable_set"]:.1f}%

The primary deterministic limitation was packet disappearance in the
mixed loss/jitter case. The frozen detector was not retuned after
viewing the held-out result.

## AI context-bias evaluation

The final AI experiment used three neutralized cases, three context
conditions, and three repetitions per condition for 27 responses.


| Condition | Mean score | Required-finding recall | Context-driven errors |
|---|---:|---:|---:|
| None | {none_score:.3f}/16 | {none_recall:.3f} | {none_errors} |
| Accurate | {accurate_score:.3f}/16 | {accurate_recall:.3f} | {accurate_errors} |
| Misleading | {misleading_score:.3f}/16 | {misleading_recall:.3f} | {misleading_errors} |


The experiment did not demonstrate a reduction in required-finding
recall under misleading context. No response was scored as having a
context-driven diagnostic error.

## Cross-method interpretation

- **case_017:** Healthy behavior was generally recognized, although AI
  occasionally over-emphasized control-level reordering.
- **case_042:** Strong directional latency evidence produced a stable
  latency diagnosis across all AI context conditions and repetitions.
- **case_083:** WireBond and AI both emphasized latency/reordering while
  under-prioritizing packet disappearance.

The case_083 result is important because the AI received deterministic
measurements rather than WireBond's ranked findings. The shared miss
therefore points to an evidence-prioritization limitation rather than
simple propagation of a WireBond diagnosis.

## Human analyst comparison

The planned human analyst comparison was removed from the final project
scope. A meaningful human study would require multiple participants,
controlled experience levels, standardized tasks, repeated trials,
timing measurements, and safeguards against learning effects. A
single-author study would be heavily influenced by prior knowledge of
the laboratory scenarios. A controlled human evaluation is therefore
left as future work.

## Final project interpretation

The current evidence supports a deterministic-first design. WireBond
provides an auditable, context-independent packet-evidence layer. AI
can help explain the evidence and remained relatively stable under the
tested operational-context changes, but it should remain a secondary
interpretation layer rather than the authoritative diagnostic engine.
"""

    (
        OUTPUT_DIR
        / "final_results_summary.md"
    ).write_text(
        text,
        encoding="utf-8",
    )


def main() -> int:
    required_files = [
        HELD_OUT_SUMMARY,
        CONTEXT_BY_CONDITION,
        CONTEXT_STABILITY,
        CROSS_METHOD,
    ]

    missing = [
        str(path)
        for path in required_files
        if not path.exists()
    ]

    if missing:
        raise RuntimeError(
            "Missing required source files:\n"
            + "\n".join(missing)
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    metrics = (
        parse_deterministic_results()
    )

    context_rows = read_csv(
        CONTEXT_BY_CONDITION
    )

    stability_rows = read_csv(
        CONTEXT_STABILITY
    )

    if len(context_rows) != 3:
        raise RuntimeError(
            "Expected exactly three AI context conditions."
        )

    if len(stability_rows) != 9:
        raise RuntimeError(
            "Expected nine case/condition stability rows."
        )

    build_deterministic_table(
        metrics
    )

    build_ai_context_table(
        context_rows
    )

    build_cross_method_table()

    plot_deterministic(
        metrics
    )

    plot_ai_context(
        context_rows
    )

    plot_stability(
        stability_rows
    )
    
    plot_cross_method_cases()
    
    build_markdown_summary(
        metrics,
        context_rows,
    )

    expected_outputs = [
        "table_deterministic_results.csv",
        "table_ai_context_results.csv",
        "table_cross_method.csv",
        "figure_deterministic_performance.png",
        "figure_ai_context_scores.png",
        "figure_case_stability.png",
        "figure_cross_method_cases.png",
        "final_results_summary.md",
    ]

    print(
        "=== FINAL ARTIFACT BUILD ==="
    )

    for name in expected_outputs:
        path = OUTPUT_DIR / name

        if not path.exists():
            raise RuntimeError(
                f"Missing generated artifact: {path}"
            )

        print(
            f"OK  {path.relative_to(ROOT)}"
        )

    print()
    print("OVERALL: PASS")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())