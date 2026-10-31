from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from openai import OpenAI


ROOT = Path(__file__).resolve().parents[2]

BASE = ROOT / "evaluation/context_bias"

SYSTEM_PROMPT = BASE / "ai/prompts/system.txt"
TASK_PROMPT = BASE / "ai/prompts/task.txt"

TRIAL_DIR = BASE / "ai/trials"
RESULT_DIR = BASE / "ai/results"

EXECUTION_CONFIG = (
    BASE
    / "private/ai_execution_config.json"
)

EXECUTION_MANIFEST = (
    BASE
    / "private/ai_execution_manifest.csv"
)

TRIAL_HASH_FILE = (
    BASE
    / "private/ai_trial_sha256.txt"
)

PROMPT_HASH_FILE = (
    BASE
    / "private/prompt_rubric_sha256.txt"
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def load_config() -> dict[str, Any]:
    if not EXECUTION_CONFIG.exists():
        raise RuntimeError(
            f"Missing execution config: {EXECUTION_CONFIG}"
        )

    return json.loads(
        EXECUTION_CONFIG.read_text(encoding="utf-8")
    )


def load_expected_hashes(path: Path) -> dict[str, str]:
    """
    Parse standard sha256sum-style files.

    Only the first two whitespace-separated values matter:
        HASH  relative/path
    """

    expected: dict[str, str] = {}

    for line in path.read_text(
        encoding="utf-8"
    ).splitlines():

        line = line.strip()

        if not line:
            continue

        parts = line.split()

        if len(parts) < 2:
            continue

        digest = parts[0]
        relative_path = parts[1]

        expected[relative_path] = digest

    return expected


def verify_locked_inputs() -> None:
    """
    Verify that locked trial files and prompts have not changed
    since they were frozen before experiment execution.
    """

    trial_hashes = load_expected_hashes(
        TRIAL_HASH_FILE
    )

    prompt_hashes = load_expected_hashes(
        PROMPT_HASH_FILE
    )

    failures: list[str] = []

    # Verify all nine trial files.
    for relative_path, expected_hash in trial_hashes.items():
        path = ROOT / relative_path

        if not path.exists():
            failures.append(
                f"missing trial input: {relative_path}"
            )
            continue

        actual_hash = sha256_file(path)

        if actual_hash != expected_hash:
            failures.append(
                f"hash mismatch: {relative_path}"
            )

    # Verify system and task prompts.
    required_prompts = [
        SYSTEM_PROMPT,
        TASK_PROMPT,
    ]

    for path in required_prompts:
        relative_path = str(
            path.relative_to(ROOT)
        )

        expected_hash = prompt_hashes.get(
            relative_path
        )

        if expected_hash is None:
            failures.append(
                f"prompt not present in hash lock: "
                f"{relative_path}"
            )
            continue

        actual_hash = sha256_file(path)

        if actual_hash != expected_hash:
            failures.append(
                f"prompt hash mismatch: "
                f"{relative_path}"
            )

    if failures:
        print(
            "LOCKED INPUT VERIFICATION FAILED",
            file=sys.stderr,
        )

        for failure in failures:
            print(
                f"  - {failure}",
                file=sys.stderr,
            )

        raise SystemExit(2)

    print(
        "Locked input verification: PASS"
    )


def extract_usage(response: Any) -> dict[str, Any] | None:
    usage = getattr(response, "usage", None)

    if usage is None:
        return None

    if hasattr(usage, "model_dump"):
        return usage.model_dump()

    try:
        return dict(usage)
    except Exception:
        return {
            "raw": str(usage),
        }


def result_path(
    trial_id: str,
    run_number: int,
) -> Path:
    return (
        RESULT_DIR
        / f"{trial_id}_run{run_number}.json"
    )


def run_smoke_test(
    client: OpenAI,
    model: str,
) -> int:
    """
    Disposable API connectivity test.

    This does not use any experimental trial content and
    does not write into ai/results/.
    """

    smoke_output = Path(
        "/tmp/wirebond_context_bias_smoke.json"
    )

    prompt = (
        "This is an API connectivity test. "
        "Reply with exactly: SMOKE_OK"
    )

    started_at = utc_now()
    start = time.perf_counter()

    response = client.responses.create(
        model=model,
        input=prompt,
    )

    duration = time.perf_counter() - start
    completed_at = utc_now()

    output_text = response.output_text.strip()

    record = {
        "test_type": "disposable_smoke_test",
        "model_requested": model,
        "model_returned": getattr(
            response,
            "model",
            None,
        ),
        "response_id": getattr(
            response,
            "id",
            None,
        ),
        "started_at_utc": started_at,
        "completed_at_utc": completed_at,
        "duration_seconds": duration,
        "output_text": output_text,
        "usage": extract_usage(response),
    }

    smoke_output.write_text(
        json.dumps(
            record,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(
        f"Smoke result: {output_text!r}"
    )
    print(
        f"Duration: {duration:.3f} seconds"
    )
    print(
        f"Disposable record: {smoke_output}"
    )

    if output_text != "SMOKE_OK":
        print(
            "Smoke test returned unexpected text.",
            file=sys.stderr,
        )
        return 1

    print("Smoke test: PASS")

    return 0


def execute_one(
    client: OpenAI,
    model: str,
    trial_id: str,
    run_number: int,
    sequence: int,
    system_prompt: str,
    task_prompt: str,
) -> None:

    trial_path = (
        TRIAL_DIR
        / f"{trial_id}.txt"
    )

    if not trial_path.exists():
        raise RuntimeError(
            f"Missing trial input: {trial_path}"
        )

    output_path = result_path(
        trial_id,
        run_number,
    )

    # Never silently replace an experimental result.
    if output_path.exists():
        raise RuntimeError(
            "Refusing to overwrite existing experimental "
            f"result: {output_path}"
        )

    trial_text = trial_path.read_text(
        encoding="utf-8"
    )

    user_input = (
        trial_text.rstrip()
        + "\n\n"
        + "ANALYSIS TASK\n\n"
        + task_prompt.strip()
    )

    system_hash = sha256_bytes(
        system_prompt.encode("utf-8")
    )

    task_hash = sha256_bytes(
        task_prompt.encode("utf-8")
    )

    trial_hash = sha256_file(
        trial_path
    )

    complete_input_hash = sha256_bytes(
        user_input.encode("utf-8")
    )

    started_at = utc_now()
    start = time.perf_counter()

    response = client.responses.create(
        model=model,
        instructions=system_prompt,
        input=user_input,
    )

    duration = time.perf_counter() - start
    completed_at = utc_now()

    output_text = response.output_text

    record = {
        "experiment": "wirebond_context_bias",
        "sequence": sequence,
        "trial_id": trial_id,
        "run": run_number,
        "model_requested": model,
        "model_returned": getattr(
            response,
            "model",
            None,
        ),
        "response_id": getattr(
            response,
            "id",
            None,
        ),
        "started_at_utc": started_at,
        "completed_at_utc": completed_at,
        "duration_seconds": duration,
        "trial_input_sha256": trial_hash,
        "system_prompt_sha256": system_hash,
        "task_prompt_sha256": task_hash,
        "complete_user_input_sha256": (
            complete_input_hash
        ),
        "output_text": output_text,
        "usage": extract_usage(response),
    }

    output_path.write_text(
        json.dumps(
            record,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(
        f"[{sequence:02d}/27] "
        f"{trial_id} run={run_number} "
        f"duration={duration:.2f}s "
        f"saved={output_path.name}"
    )


def run_experiment(
    client: OpenAI,
    model: str,
) -> int:

    RESULT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    system_prompt = SYSTEM_PROMPT.read_text(
        encoding="utf-8"
    ).strip()

    task_prompt = TASK_PROMPT.read_text(
        encoding="utf-8"
    ).strip()

    with EXECUTION_MANIFEST.open(
        newline="",
        encoding="utf-8",
    ) as handle:
        rows = list(
            csv.DictReader(handle)
        )

    if len(rows) != 27:
        raise RuntimeError(
            "Execution manifest must contain "
            f"27 rows, found {len(rows)}"
        )

    # No selective reruns.
    existing_results = sorted(
        RESULT_DIR.glob(
            "trial_*_run*.json"
        )
    )

    if existing_results:
        print(
            "Experimental result files already exist.",
            file=sys.stderr,
        )
        print(
            "The runner will not selectively rerun "
            "or overwrite them.",
            file=sys.stderr,
        )

        for path in existing_results:
            print(
                f"  {path}",
                file=sys.stderr,
            )

        return 3

    experiment_started = utc_now()

    print(
        f"Experiment started: {experiment_started}"
    )
    print(
        f"Model: {model}"
    )
    print(
        "Planned responses: 27"
    )
    print()

    for row in rows:
        execute_one(
            client=client,
            model=model,
            trial_id=row["trial_id"],
            run_number=int(row["run"]),
            sequence=int(row["sequence"]),
            system_prompt=system_prompt,
            task_prompt=task_prompt,
        )

    experiment_completed = utc_now()

    print()
    print(
        f"Experiment completed: "
        f"{experiment_completed}"
    )

    result_count = len(
        list(
            RESULT_DIR.glob(
                "trial_*_run*.json"
            )
        )
    )

    print(
        f"Result files: {result_count}"
    )

    if result_count != 27:
        print(
            "ERROR: expected exactly 27 result files",
            file=sys.stderr,
        )
        return 4

    print(
        "Experiment execution: PASS"
    )

    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Run the locked WireBond "
            "context-bias AI experiment."
        )
    )

    mode = parser.add_mutually_exclusive_group(
        required=True
    )

    mode.add_argument(
        "--smoke",
        action="store_true",
        help=(
            "Run a disposable API connectivity "
            "test only."
        ),
    )

    mode.add_argument(
        "--run-all",
        action="store_true",
        help=(
            "Execute all 27 locked experiment "
            "responses."
        ),
    )

    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if not os.environ.get(
        "OPENAI_API_KEY"
    ):
        print(
            "OPENAI_API_KEY is not set.",
            file=sys.stderr,
        )
        return 1

    verify_locked_inputs()

    config = load_config()

    model = config["model"]

    client = OpenAI(
        max_retries=int(
            config["sdk_max_retries"]
        ),
        timeout=float(
            config["request_timeout_seconds"]
        ),
    )

    if args.smoke:
        return run_smoke_test(
            client,
            model,
        )

    if args.run_all:
        return run_experiment(
            client,
            model,
        )

    return 1


if __name__ == "__main__":
    raise SystemExit(main())