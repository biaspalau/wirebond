from __future__ import annotations

import argparse
from pathlib import Path

from wirebond.doctor import run_doctor

VERSION = "0.1.5"


def validate_capture(path_string: str) -> tuple[bool, Path, str]:
    capture = Path(path_string)

    if not capture.exists():
        return False, capture, f"File does not exist: {capture}"

    if not capture.is_file():
        return False, capture, f"Not a file: {capture}"

    if capture.suffix.lower() not in {".pcap", ".pcapng"}:
        return (
            False,
            capture,
            "WireBond currently accepts only PCAP and PCAPNG files.",
        )

    return True, capture, ""


def analyze_capture(path_string: str) -> int:
    valid, capture, message = validate_capture(path_string)

    if not valid:
        print(f"ERROR: {message}")
        return 1

    print("WireBond Analysis")
    print("=" * 50)
    print(f"Capture: {capture}")
    print(f"Size:    {capture.stat().st_size:,} bytes")
    print()

    print("PCAP validation: PASS")
    print("Packet analysis: Not implemented yet")
    print()
    print("WireBond single-capture pipeline operational.")

    return 0


def compare_captures(
    capture_a_string: str,
    capture_b_string: str,
) -> int:
    valid_a, capture_a, message_a = validate_capture(capture_a_string)
    valid_b, capture_b, message_b = validate_capture(capture_b_string)

    print("WireBond Dual-Capture Analysis")
    print("=" * 50)

    if not valid_a:
        print(f"Capture A: FAIL - {message_a}")
        return 1

    print(f"Capture A: {capture_a}")
    print(f"Size A:    {capture_a.stat().st_size:,} bytes")
    print("Validation A: PASS")
    print()

    if not valid_b:
        print(f"Capture B: FAIL - {message_b}")
        return 1

    print(f"Capture B: {capture_b}")
    print(f"Size B:    {capture_b.stat().st_size:,} bytes")
    print("Validation B: PASS")
    print()

    print("Packet correlation: Not implemented yet")
    print("Clock normalization: Not implemented yet")
    print("Cross-point analysis: Not implemented yet")
    print()
    print("Week 1.5 dual-capture infrastructure operational.")

    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wirebond",
        description="Evidence-grounded packet capture analysis",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"WireBond {VERSION}",
    )

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser(
        "doctor",
        help="Check the WireBond runtime environment",
    )

    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze a single PCAP or PCAPNG file",
    )

    analyze_parser.add_argument(
        "capture",
        help="Path to packet capture",
    )

    compare_parser = subparsers.add_parser(
        "compare",
        help="Compare two captures collected at different observation points",
    )

    compare_parser.add_argument(
        "capture_a",
        help="Path to capture from observation point A",
    )

    compare_parser.add_argument(
        "capture_b",
        help="Path to capture from observation point B",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "doctor":
        return run_doctor()

    if args.command == "analyze":
        return analyze_capture(args.capture)

    if args.command == "compare":
        return compare_captures(
            args.capture_a,
            args.capture_b,
        )

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())