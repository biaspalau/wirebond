"""Command-line interface for WireBond."""

from __future__ import annotations

import argparse
from pathlib import Path

from wirebond.analysis.host_summary import build_host_summary
from wirebond.analysis.matching import (
    compare_packets,
    fingerprint_count_differences,
)
from wirebond.config import AnalysisConfig, validate_ip
from wirebond.doctor import run_doctor
from wirebond.ingest.tshark import TsharkError, TsharkReader

VERSION = "0.3.0"


def argparse_ip(value: str) -> str:
    """Validate --ip values for argparse."""
    try:
        return validate_ip(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def validate_capture_path(path: str) -> Path:
    """Perform basic filesystem and extension checks."""
    capture = Path(path)

    if not capture.exists():
        raise ValueError(f"Capture does not exist: {capture}")

    if not capture.is_file():
        raise ValueError(f"Capture is not a file: {capture}")

    if capture.suffix.lower() not in {".pcap", ".pcapng"}:
        raise ValueError(
            "Unsupported file extension. Expected .pcap or .pcapng."
        )

    return capture


def print_summary(
    *,
    capture: Path,
    target_ip: str | None,
    total_packets: int,
    duration_seconds: float,
    packets: list,
) -> None:
    """Print a host/global summary to the console."""
    summary = build_host_summary(
        packets,
        target_ip=target_ip,
    )

    print()
    print("WireBond Analysis")
    print("=" * 60)
    print(f"Capture:               {capture}")
    print(f"Total capture packets: {total_packets:>10}")
    print(f"Capture duration:      {duration_seconds:>9.3f} s")

    if target_ip:
        print("Analysis scope:         host")
        print(f"Target IP:              {target_ip}")
    else:
        print("Analysis scope:         global")

    print(f"Packets analyzed:      {summary.packet_count:>10}")

    print()
    print("Traffic")
    print("-" * 60)
    print(f"TCP packets:           {summary.tcp_packets:>10}")
    print(f"UDP packets:           {summary.udp_packets:>10}")
    print(f"ICMP packets:          {summary.icmp_packets:>10}")
    print(f"Other packets:         {summary.other_packets:>10}")
    print(f"TCP connections:       {summary.tcp_connections:>10}")

    if target_ip:
        print()
        print("Peers")
        print("-" * 60)

        if summary.peers:
            for peer in sorted(summary.peers):
                print(peer)
        else:
            print("No peers observed.")

    print()
    print("TCP Observations")
    print("-" * 60)
    print(f"Retransmissions:       {summary.retransmissions:>10}")
    print(f"Fast retransmissions:  {summary.fast_retransmissions:>10}")
    print(f"Out-of-order:          {summary.out_of_order:>10}")
    print(f"Duplicate ACKs:        {summary.duplicate_acks:>10}")
    print(f"Lost-segment flags:    {summary.lost_segments:>10}")
    print(f"Zero Window:           {summary.zero_windows:>10}")
    print(f"Window Full:           {summary.window_full:>10}")
    print(f"TCP resets:            {summary.resets:>10}")


def analyze_capture(
    path: str,
    target_ip: str | None,
) -> int:
    """Analyze one packet capture."""
    try:
        capture = validate_capture_path(path)
        reader = TsharkReader()

        validation = reader.validate(capture)

        if not validation.valid:
            print(f"ERROR: {validation.message}")
            return 2

        if validation.empty:
            print(f"Capture is valid but empty: {capture}")
            return 0

        stats = reader.scan_stats(capture)

        config = AnalysisConfig(target_ip=target_ip)

        packets = list(
            reader.read_packets(
                capture,
                capture_id="capture_a",
                config=config,
            )
        )

        print_summary(
            capture=capture,
            target_ip=config.target_ip,
            total_packets=stats.packet_count,
            duration_seconds=stats.duration_seconds,
            packets=packets,
        )

        return 0

    except (ValueError, TsharkError) as exc:
        print(f"ERROR: {exc}")
        return 2


def compare_captures(
    path_a: str,
    path_b: str,
    target_ip: str | None,
) -> int:
    """Compare two captures using a common analysis scope."""
    try:
        capture_a = validate_capture_path(path_a)
        capture_b = validate_capture_path(path_b)

        reader = TsharkReader()

        # Validate both captures before parsing them.
        for capture in (capture_a, capture_b):
            validation = reader.validate(capture)

            if not validation.valid:
                print(f"ERROR: {capture}: {validation.message}")
                return 2

            if validation.empty:
                print(f"ERROR: Capture is empty: {capture}")
                return 2

        config = AnalysisConfig(target_ip=target_ip)

        # Parse Capture A.
        packets_a = list(
            reader.read_packets(
                capture_a,
                capture_id="capture_a",
                config=config,
            )
        )

        # Parse Capture B using the same analysis scope.
        packets_b = list(
            reader.read_packets(
                capture_b,
                capture_id="capture_b",
                config=config,
            )
        )

        print()
        print("WireBond Capture Comparison")
        print("=" * 60)
        print(f"Capture A: {capture_a}")
        print(f"Capture B: {capture_b}")

        if config.target_ip:
            print(f"Target IP: {config.target_ip}")
        else:
            print("Scope: global")

        print(f"Packets at A: {len(packets_a)}")
        print(f"Packets at B: {len(packets_b)}")

        # ------------------------------------------------------------
        # Packet correlation
        # ------------------------------------------------------------

        comparison = compare_packets(
            packets_a,
            packets_b,
        )

        print()
        print("Packet Correlation")
        print("-" * 60)
        print(f"Eligible TCP packets A: {comparison.eligible_a:>10}")
        print(f"Eligible TCP packets B: {comparison.eligible_b:>10}")
        print(f"Matched packets:        {comparison.matched_count:>10}")
        print(f"Only at A:              {comparison.only_a_count:>10}")
        print(f"Only at B:              {comparison.only_b_count:>10}")
        print(
            f"Match rate A -> B:      "
            f"{comparison.match_rate_a * 100:>9.2f}%"
        )

        # Add reverse coverage so the report is not biased toward A.
        if comparison.eligible_b > 0:
            match_rate_b = (
                comparison.matched_count / comparison.eligible_b
            )

            print(
                f"Match rate B -> A:      "
                f"{match_rate_b * 100:>9.2f}%"
            )

        median_delta = comparison.attributes.get(
            "median_timestamp_delta_seconds"
        )

        if isinstance(median_delta, (int, float)):
            print(
                f"Median timestamp delta: "
                f"{median_delta * 1000:>9.3f} ms"
            )

        # ------------------------------------------------------------
        # Fingerprint multiplicity
        # ------------------------------------------------------------

        differences = fingerprint_count_differences(
            packets_a,
            packets_b,
        )

        extra_at_a = 0
        extra_at_b = 0

        for count_a, count_b in differences.values():
            if count_a > count_b:
                extra_at_a += count_a - count_b
            elif count_b > count_a:
                extra_at_b += count_b - count_a

        print()
        print("Fingerprint Multiplicity")
        print("-" * 60)
        print(
            f"Fingerprints with count differences: "
            f"{len(differences):>10}"
        )
        print(
            f"Extra observations at A:             "
            f"{extra_at_a:>10}"
        )
        print(
            f"Extra observations at B:             "
            f"{extra_at_b:>10}"
        )

        # ------------------------------------------------------------
        # Interpretation
        # ------------------------------------------------------------

        print()
        print("Interpretation")
        print("-" * 60)
        print(
            "Only-at-A and only-at-B observations are not automatically "
            "classified as packet loss or duplication."
        )
        print(
            "Capture boundaries, capture loss, offload behavior, and "
            "packet transformations must also be considered."
        )
        print(
            "Clock normalization and higher-level cross-point findings "
            "remain future analysis stages."
        )

        # ------------------------------------------------------------
        # Sample unmatched A packets
        # ------------------------------------------------------------

        if comparison.only_a:
            print()
            print("Sample packets observed only at A")
            print("-" * 60)

            for packet in comparison.only_a[:10]:
                print(
                    f"frame={packet.frame_number} "
                    f"time={packet.timestamp:.6f} "
                    f"{packet.src_ip}:{packet.src_port} -> "
                    f"{packet.dst_ip}:{packet.dst_port} "
                    f"seq={packet.tcp_seq} "
                    f"ack={packet.tcp_ack} "
                    f"len={packet.payload_length}"
                )

        # ------------------------------------------------------------
        # Sample unmatched B packets
        # ------------------------------------------------------------

        if comparison.only_b:
            print()
            print("Sample packets observed only at B")
            print("-" * 60)

            for packet in comparison.only_b[:10]:
                print(
                    f"frame={packet.frame_number} "
                    f"time={packet.timestamp:.6f} "
                    f"{packet.src_ip}:{packet.src_port} -> "
                    f"{packet.dst_ip}:{packet.dst_port} "
                    f"seq={packet.tcp_seq} "
                    f"ack={packet.tcp_ack} "
                    f"len={packet.payload_length}"
                )

        return 0

    except (ValueError, TsharkError) as exc:
        print(f"ERROR: {exc}")
        return 2


def build_parser() -> argparse.ArgumentParser:
    """Create the WireBond argument parser."""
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
        help="Check the WireBond environment",
    )

    # ------------------------------------------------------------
    # analyze
    # ------------------------------------------------------------

    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze a single capture",
    )

    analyze_parser.add_argument(
        "capture",
        help="Path to a PCAP or PCAPNG file",
    )

    analyze_parser.add_argument(
        "--ip",
        type=argparse_ip,
        help=(
            "Analyze only traffic involving this IPv4 or IPv6 address "
            "in either direction"
        ),
    )

    # ------------------------------------------------------------
    # compare
    # ------------------------------------------------------------

    compare_parser = subparsers.add_parser(
        "compare",
        help="Compare two packet captures",
    )

    compare_parser.add_argument(
        "capture_a",
        help="Path to capture A",
    )

    compare_parser.add_argument(
        "capture_b",
        help="Path to capture B",
    )

    compare_parser.add_argument(
        "--ip",
        type=argparse_ip,
        help=(
            "Restrict both captures to traffic involving this "
            "IPv4 or IPv6 address"
        ),
    )

    return parser


def main() -> int:
    """WireBond CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "doctor":
        return run_doctor()

    if args.command == "analyze":
        return analyze_capture(
            args.capture,
            args.ip,
        )

    if args.command == "compare":
        return compare_captures(
            args.capture_a,
            args.capture_b,
            args.ip,
        )

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
