from __future__ import annotations

import platform
import shutil
import subprocess
import sys


# def check_tshark() -> tuple[bool, str]:
#     return check_tool("tshark", "TShark")


def check_tool(command: str, display_name: str | None = None) -> tuple[bool, str]:
    name = display_name or command
    tool = shutil.which(command)

    if not tool:
        return False, f"{name} was not found in PATH"

    for version_option in ("--version", "-V"):
        try:
            result = subprocess.run(
                [tool, version_option],
                capture_output=True,
                text=True,
                check=True,
            )
            break
        except subprocess.SubprocessError as exc:
            error = exc
    else:
        return False, f"{name} execution failed: {error}"

    first_line = result.stdout.splitlines()[0]

    return True, first_line


def run_doctor() -> int:
    print("WireBond Environment Check")
    print("=" * 40)

    print(f"Python:   {sys.version.split()[0]}")
    print(f"Platform: {platform.platform()}")

    checks = {
        # "TShark": check_tshark(),
        "Tshark": check_tool("tshark"),
        "ip": check_tool("ip"),
        "tc": check_tool("tc"),
        "tcpdump": check_tool("tcpdump"),
        "iperf3": check_tool("iperf3"),
    }

    for name, (_, message) in checks.items():
        print(f"{name}:   {message}")

    print("-" * 40)

    if all(ok for ok, _ in checks.values()):
        print("STATUS: READY")
        return 0

    print("STATUS: FAILED")
    return 1
