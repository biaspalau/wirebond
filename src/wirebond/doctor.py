from __future__ import annotations

import platform
import shutil
import subprocess
import sys


def check_tshark() -> tuple[bool, str]:
    tshark = shutil.which("tshark")

    if not tshark:
        return False, "TShark was not found in PATH"

    try:
        result = subprocess.run(
            [tshark, "--version"],
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.SubprocessError as exc:
        return False, f"TShark execution failed: {exc}"

    first_line = result.stdout.splitlines()[0]

    return True, first_line


def run_doctor() -> int:
    print("WireBond Environment Check")
    print("=" * 40)

    print(f"Python:   {sys.version.split()[0]}")
    print(f"Platform: {platform.platform()}")

    tshark_ok, tshark_message = check_tshark()

    print(f"TShark:   {tshark_message}")

    print("-" * 40)

    if tshark_ok:
        print("STATUS: READY")
        return 0

    print("STATUS: FAILED")
    return 1
