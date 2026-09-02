from __future__ import annotations

import argparse
from pathlib import Path

from wirebond.doctor import run_doctor

VERSION = "0.1.0"


def analyze_capture(path_string: str) -> int:
    capture = Path(path_string)

    if not capture.exists():
        print(f"ERROR: File does not exist: {capture}")
        return 1

    if not capture.is_file():
        print(f"ERROR: Not a file: {capture}")
        return 1

    if capture.suffix.lower() not in {".pcap", ".pcapng"}:
        print("ERROR: WireBond currently accepts only PCAP and PCAPNG files.")
        return 1

    print("WireBond Analysis")
    print("=" * 40)
    print(f"Capture: {capture}")
    print(f"Size:    {capture.stat().st_size:,} bytes")
    print()
    print("PCAP validation: PASS")
    print("Packet analysis: Not implemented yet")
    print()
    print("Week 1 pipeline operational.")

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
        help="Analyze a PCAP or PCAPNG file",
    )

    analyze_parser.add_argument(
        "capture",
        help="Path to packet capture",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "doctor":
        return run_doctor()

    if args.command == "analyze":
        return analyze_capture(args.capture)

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())