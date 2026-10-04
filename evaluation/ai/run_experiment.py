"""Run repeated WireBond AI evaluation experiments."""

from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

from openai import OpenAI


@dataclass(frozen=True)
class ExperimentResult:
    """One AI experiment response."""

    scenario_id: str
    condition: str
    run_number: int

    model: str

    started_at: str
    duration_seconds: float

    input_file: str

    response_text: str


def read_text(path: Path) -> str:
    """Read UTF-8 text file."""
    return path.read_text(
        encoding="utf-8"
    )


def build_input(
    *,
    system_prompt: str,
    task_prompt: str,
    evidence_text: str,
) -> str:
    """Build the experiment prompt."""

    return (
        f"{task_prompt}\n\n"
        "=== INVESTIGATION INPUT ===\n"
        f"{evidence_text}\n"
    )


def run_once(
    *,
    client: OpenAI,
    model: str,
    system_prompt: str,
    task_prompt: str,
    evidence_text: str,
) -> tuple[str, float]:
    """Run one model request."""

    started = time.perf_counter()

    response = client.responses.create(
        model=model,
        instructions=system_prompt,
        input=build_input(
            system_prompt=system_prompt,
            task_prompt=task_prompt,
            evidence_text=evidence_text,
        ),
    )

    duration = (
        time.perf_counter()
        - started
    )

    return (
        response.output_text,
        duration,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Run repeated AI experiments for WireBond."
        )
    )

    parser.add_argument(
        "--scenario",
        required=True,
        help="Scenario identifier.",
    )

    parser.add_argument(
        "--condition",
        required=True,
        choices=[
            "raw",
            "wirebond",
        ],
        help="Experiment input condition.",
    )

    parser.add_argument(
        "--input",
        required=True,
        type=Path,
        help="Input evidence file.",
    )

    parser.add_argument(
        "--system-prompt",
        default=Path(
            "evaluation/ai/prompts/system.txt"
        ),
        type=Path,
    )

    parser.add_argument(
        "--task-prompt",
        default=Path(
            "evaluation/ai/prompts/task.txt"
        ),
        type=Path,
    )

    parser.add_argument(
        "--runs",
        type=int,
        default=3,
    )

    parser.add_argument(
        "--model",
        default=os.environ.get(
            "WIREBOND_AI_MODEL",
            "",
        ),
        help=(
            "OpenAI model identifier. "
            "Can also be supplied via WIREBOND_AI_MODEL."
        ),
    )

    parser.add_argument(
        "--output-dir",
        default=Path(
            "evaluation/ai/results"
        ),
        type=Path,
    )

    args = parser.parse_args()

    if args.runs < 1:
        parser.error(
            "--runs must be at least 1."
        )

    if not args.model:
        parser.error(
            "Specify --model or set WIREBOND_AI_MODEL."
        )

    if not args.input.exists():
        parser.error(
            f"Input does not exist: {args.input}"
        )

    if not args.system_prompt.exists():
        parser.error(
            "System prompt file does not exist: "
            f"{args.system_prompt}"
        )

    if not args.task_prompt.exists():
        parser.error(
            "Task prompt file does not exist: "
            f"{args.task_prompt}"
        )

    if not os.environ.get(
        "OPENAI_API_KEY"
    ):
        parser.error(
            "OPENAI_API_KEY is not set."
        )

    evidence_text = read_text(
        args.input
    )

    system_prompt = read_text(
        args.system_prompt
    )

    task_prompt = read_text(
        args.task_prompt
    )

    args.output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    client = OpenAI()

    all_results: list[
        ExperimentResult
    ] = []

    for run_number in range(
        1,
        args.runs + 1,
    ):
        started_at = (
            datetime.now(UTC)
            .isoformat()
        )

        print(
            f"Running "
            f"{args.scenario} "
            f"{args.condition} "
            f"run {run_number}/{args.runs}"
        )

        response_text, duration = run_once(
            client=client,
            model=args.model,
            system_prompt=system_prompt,
            task_prompt=task_prompt,
            evidence_text=evidence_text,
        )

        result = ExperimentResult(
            scenario_id=args.scenario,
            condition=args.condition,
            run_number=run_number,
            model=args.model,
            started_at=started_at,
            duration_seconds=duration,
            input_file=str(args.input),
            response_text=response_text,
        )

        all_results.append(result)

        individual_path = (
            args.output_dir
            / (
                f"{args.scenario}_"
                f"{args.condition}_"
                f"run{run_number}.json"
            )
        )

        individual_path.write_text(
            json.dumps(
                asdict(result),
                indent=2,
            ),
            encoding="utf-8",
        )

        print(
            f"Saved: {individual_path}"
        )

    summary_path = (
        args.output_dir
        / (
            f"{args.scenario}_"
            f"{args.condition}_"
            "summary.json"
        )
    )

    summary_path.write_text(
        json.dumps(
            [
                asdict(result)
                for result
                in all_results
            ],
            indent=2,
        ),
        encoding="utf-8",
    )

    print(
        f"Summary saved: "
        f"{summary_path}"
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
