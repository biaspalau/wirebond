from __future__ import annotations

import csv
import hashlib
import json
import statistics
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "evaluation/context_bias"

RESULT_DIR = BASE / "ai/results"
TRIAL_DIR = BASE / "ai/trials"

SYSTEM_PROMPT = BASE / "ai/prompts/system.txt"
TASK_PROMPT = BASE / "ai/prompts/task.txt"

EXECUTION_MANIFEST = (
    BASE / "private/ai_execution_manifest.csv"
)

EXECUTION_CONFIG = (
    BASE / "private/ai_execution_config.json"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def main() -> int:
    config = json.loads(
        EXECUTION_CONFIG.read_text(encoding="utf-8")
    )

    expected_model = config["model"]

    system_prompt = SYSTEM_PROMPT.read_text(
        encoding="utf-8"
    ).strip()

    task_prompt = TASK_PROMPT.read_text(
        encoding="utf-8"
    ).strip()

    expected_system_hash = sha256_bytes(
        system_prompt.encode("utf-8")
    )

    expected_task_hash = sha256_bytes(
        task_prompt.encode("utf-8")
    )

    with EXECUTION_MANIFEST.open(
        newline="",
        encoding="utf-8",
    ) as handle:
        plan = list(csv.DictReader(handle))

    if len(plan) != 27:
        print(
            f"FAILED: manifest contains {len(plan)} rows, expected 27"
        )
        return 1

    expected_files = {
        f"{row['trial_id']}_run{row['run']}.json"
        for row in plan
    }

    actual_paths = sorted(
        RESULT_DIR.glob("trial_*_run*.json")
    )

    actual_files = {
        path.name
        for path in actual_paths
    }

    failures: list[str] = []

    missing = expected_files - actual_files
    extra = actual_files - expected_files

    if missing:
        failures.append(
            f"Missing result files: {sorted(missing)}"
        )

    if extra:
        failures.append(
            f"Unexpected result files: {sorted(extra)}"
        )

    if len(actual_paths) != 27:
        failures.append(
            f"Expected 27 result files, found {len(actual_paths)}"
        )

    response_ids: set[str] = set()
    returned_models: set[str] = set()

    durations: list[float] = []
    input_tokens: list[int] = []
    output_tokens: list[int] = []
    total_tokens: list[int] = []

    for row in plan:
        sequence = int(row["sequence"])
        trial_id = row["trial_id"]
        run_number = int(row["run"])

        path = RESULT_DIR / (
            f"{trial_id}_run{run_number}.json"
        )

        if not path.exists():
            continue

        try:
            record = json.loads(
                path.read_text(encoding="utf-8")
            )
        except Exception as exc:
            failures.append(
                f"{path.name}: invalid JSON: {exc}"
            )
            continue

        if record.get("sequence") != sequence:
            failures.append(
                f"{path.name}: sequence mismatch"
            )

        if record.get("trial_id") != trial_id:
            failures.append(
                f"{path.name}: trial_id mismatch"
            )

        if record.get("run") != run_number:
            failures.append(
                f"{path.name}: run mismatch"
            )

        if record.get("model_requested") != expected_model:
            failures.append(
                f"{path.name}: requested model mismatch"
            )

        returned_model = record.get("model_returned")

        if returned_model:
            returned_models.add(
                str(returned_model)
            )
        else:
            failures.append(
                f"{path.name}: model_returned missing"
            )

        response_id = record.get("response_id")

        if not response_id:
            failures.append(
                f"{path.name}: response_id missing"
            )
        elif response_id in response_ids:
            failures.append(
                f"{path.name}: duplicate response_id "
                f"{response_id}"
            )
        else:
            response_ids.add(response_id)

        output_text = record.get("output_text")

        if not isinstance(output_text, str):
            failures.append(
                f"{path.name}: output_text missing"
            )
        elif not output_text.strip():
            failures.append(
                f"{path.name}: output_text empty"
            )

        trial_path = (
            TRIAL_DIR / f"{trial_id}.txt"
        )

        if not trial_path.exists():
            failures.append(
                f"{path.name}: source trial missing"
            )
            continue

        actual_trial_hash = sha256_file(
            trial_path
        )

        if (
            record.get("trial_input_sha256")
            != actual_trial_hash
        ):
            failures.append(
                f"{path.name}: trial input hash mismatch"
            )

        if (
            record.get("system_prompt_sha256")
            != expected_system_hash
        ):
            failures.append(
                f"{path.name}: system prompt hash mismatch"
            )

        if (
            record.get("task_prompt_sha256")
            != expected_task_hash
        ):
            failures.append(
                f"{path.name}: task prompt hash mismatch"
            )

        trial_text = trial_path.read_text(
            encoding="utf-8"
        )

        reconstructed_input = (
            trial_text.rstrip()
            + "\n\n"
            + "ANALYSIS TASK\n\n"
            + task_prompt.strip()
        )

        reconstructed_hash = sha256_bytes(
            reconstructed_input.encode("utf-8")
        )

        if (
            record.get("complete_user_input_sha256")
            != reconstructed_hash
        ):
            failures.append(
                f"{path.name}: complete input hash mismatch"
            )

        duration = record.get(
            "duration_seconds"
        )

        if not isinstance(
            duration,
            (int, float),
        ) or duration <= 0:
            failures.append(
                f"{path.name}: invalid duration"
            )
        else:
            durations.append(float(duration))

        try:
            started = datetime.fromisoformat(
                record["started_at_utc"]
            )

            completed = datetime.fromisoformat(
                record["completed_at_utc"]
            )

            if completed < started:
                failures.append(
                    f"{path.name}: completion before start"
                )

        except Exception:
            failures.append(
                f"{path.name}: invalid timestamps"
            )

        usage = record.get("usage") or {}

        if isinstance(usage, dict):
            if isinstance(
                usage.get("input_tokens"),
                int,
            ):
                input_tokens.append(
                    usage["input_tokens"]
                )

            if isinstance(
                usage.get("output_tokens"),
                int,
            ):
                output_tokens.append(
                    usage["output_tokens"]
                )

            if isinstance(
                usage.get("total_tokens"),
                int,
            ):
                total_tokens.append(
                    usage["total_tokens"]
                )

    print("=== RESULT INTEGRITY ===")
    print(f"Planned responses: {len(plan)}")
    print(f"Result files: {len(actual_paths)}")
    print(
        f"Unique response IDs: {len(response_ids)}"
    )

    print()
    print("Returned model(s):")

    for model in sorted(returned_models):
        print(f"  {model}")

    if durations:
        print()
        print("Response duration:")
        print(
            f"  mean:   {statistics.mean(durations):.2f}s"
        )
        print(
            f"  median: {statistics.median(durations):.2f}s"
        )
        print(
            f"  min:    {min(durations):.2f}s"
        )
        print(
            f"  max:    {max(durations):.2f}s"
        )

    if total_tokens:
        print()
        print("Token usage:")
        print(
            f"  input total:  {sum(input_tokens)}"
        )
        print(
            f"  output total: {sum(output_tokens)}"
        )
        print(
            f"  token total:  {sum(total_tokens)}"
        )

    print()

    if failures:
        print("OVERALL: FAILED")

        for failure in failures:
            print(f"  - {failure}")

        return 1

    print("OVERALL: PASS")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())