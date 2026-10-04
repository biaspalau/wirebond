"""Command-line interface for WireBond."""

from __future__ import annotations

import argparse
from pathlib import Path

from wirebond.analysis.boundaries import classify_boundaries
from wirebond.analysis.direction import build_direction_statistics
from wirebond.analysis.host_summary import build_host_summary
from wirebond.analysis.match_stats import calculate_match_statistics
from wirebond.analysis.matching import (
    compare_packets,
    fingerprint_count_differences,
)
from wirebond.analysis.reordering import detect_reordering
from wirebond.analysis.sequence_ranges import reconcile_sequence_ranges
from wirebond.config import AnalysisConfig, validate_ip
from wirebond.doctor import run_doctor
from wirebond.ingest.tshark import TsharkError, TsharkReader

VERSION = "0.4.0"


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

        if capture_a.resolve() == capture_b.resolve():
            raise ValueError(
                "Capture A and Capture B refer to the same file. "
                "Provide two different observation-point captures."
            )

        reader = TsharkReader()

        for capture in (capture_a, capture_b):
            validation = reader.validate(capture)

            if not validation.valid:
                print(
                    f"ERROR: {capture}: "
                    f"{validation.message}"
                )
                return 2

            if validation.empty:
                print(
                    f"ERROR: Capture is empty: "
                    f"{capture}"
                )
                return 2

        stats_a = reader.scan_stats(capture_a)
        stats_b = reader.scan_stats(capture_b)

        config = AnalysisConfig(
            target_ip=target_ip
        )

        packets_a = list(
            reader.read_packets(
                capture_a,
                capture_id="capture_a",
                config=config,
            )
        )

        packets_b = list(
            reader.read_packets(
                capture_b,
                capture_id="capture_b",
                config=config,
            )
        )

        comparison = compare_packets(
            packets_a,
            packets_b,
        )

        timing = calculate_match_statistics(
            comparison
        )

        directions = build_direction_statistics(
            comparison.matched,
            comparison.only_a,
            comparison.only_b,
        )

        boundary_a = classify_boundaries(
            comparison.only_a,
            capture_start=stats_a.start_time,
            capture_end=stats_a.end_time,
        )

        boundary_b = classify_boundaries(
            comparison.only_b,
            capture_start=stats_b.start_time,
            capture_end=stats_b.end_time,
        )

        reordering = detect_reordering(
            comparison.matched
        )

        ranges = reconcile_sequence_ranges(
            matched=comparison.matched,
            only_a=comparison.only_a,
            only_b=comparison.only_b,
        )

        differences = fingerprint_count_differences(
            packets_a,
            packets_b,
        )

        extra_at_a = 0
        extra_at_b = 0

        for count_a, count_b in differences.values():
            if count_a > count_b:
                extra_at_a += (
                    count_a - count_b
                )
            elif count_b > count_a:
                extra_at_b += (
                    count_b - count_a
                )

        # ------------------------------------------------------------
        # Header
        # ------------------------------------------------------------

        print()
        print("WireBond Capture Comparison")
        print("=" * 72)

        print(f"Capture A: {capture_a}")
        print(f"Capture B: {capture_b}")

        if config.target_ip:
            print(
                f"Target IP: {config.target_ip}"
            )
        else:
            print("Scope: global")

        print(
            f"Packets at A: "
            f"{len(packets_a)}"
        )

        print(
            f"Packets at B: "
            f"{len(packets_b)}"
        )

        # ------------------------------------------------------------
        # Exact packet correlation
        # ------------------------------------------------------------

        print()
        print("Exact Packet Correlation")
        print("-" * 72)

        print(
            f"Eligible TCP packets A: "
            f"{comparison.eligible_a:>10}"
        )

        print(
            f"Eligible TCP packets B: "
            f"{comparison.eligible_b:>10}"
        )

        print(
            f"Exact matched packets:  "
            f"{comparison.matched_count:>10}"
        )

        print(
            f"Exact only at A:         "
            f"{comparison.only_a_count:>10}"
        )

        print(
            f"Exact only at B:         "
            f"{comparison.only_b_count:>10}"
        )

        print(
            f"Exact coverage A -> B:   "
            f"{timing.match_rate_a * 100:>9.2f}%"
        )

        print(
            f"Exact coverage B -> A:   "
            f"{timing.match_rate_b * 100:>9.2f}%"
        )

        # ------------------------------------------------------------
        # Timestamp statistics
        # ------------------------------------------------------------

        print()
        print("Observed Timestamp Delta")
        print("-" * 72)

        if timing.median_delta_ms is None:
            print("No timing samples available.")
        else:
            print(
                f"Median:      "
                f"{timing.median_delta_ms:>12.3f} ms"
            )

            print(
                f"Mean:        "
                f"{timing.mean_delta_ms:>12.3f} ms"
            )

            print(
                f"Std dev:     "
                f"{timing.stddev_delta_ms:>12.3f} ms"
            )

            print(
                f"P25:         "
                f"{timing.p25_delta_ms:>12.3f} ms"
            )

            print(
                f"P75:         "
                f"{timing.p75_delta_ms:>12.3f} ms"
            )

            print(
                f"P95:         "
                f"{timing.p95_delta_ms:>12.3f} ms"
            )

            print(
                f"IQR:         "
                f"{timing.iqr_delta_ms:>12.3f} ms"
            )

            print(
                f"Minimum:     "
                f"{timing.min_delta_ms:>12.3f} ms"
            )

            print(
                f"Maximum:     "
                f"{timing.max_delta_ms:>12.3f} ms"
            )

        # ------------------------------------------------------------
        # Directional statistics
        # ------------------------------------------------------------

        print()
        print("Directional Correlation")
        print("-" * 72)

        if not directions:
            print(
                "No directional statistics available."
            )
        else:
            for item in directions:
                print()
                print(item.direction)

                print(
                    f"  Exact matched: "
                    f"{item.matched}"
                )

                print(
                    f"  Only at A:     "
                    f"{item.only_a}"
                )

                print(
                    f"  Only at B:     "
                    f"{item.only_b}"
                )

                if (
                    item.median_delta_ms
                    is not None
                ):
                    print(
                        f"  Median delta:  "
                        f"{item.median_delta_ms:.3f} ms"
                    )

        # ------------------------------------------------------------
        # Boundary classification
        # ------------------------------------------------------------

        print()
        print("Capture-Boundary Classification")
        print("-" * 72)

        print("Only-at-A observations")

        print(
            f"  Total:       "
            f"{boundary_a.total}"
        )

        print(
            f"  Near start:  "
            f"{boundary_a.near_start}"
        )

        print(
            f"  Near end:    "
            f"{boundary_a.near_end}"
        )

        print(
            f"  Interior:    "
            f"{boundary_a.interior}"
        )

        print()

        print("Only-at-B observations")

        print(
            f"  Total:       "
            f"{boundary_b.total}"
        )

        print(
            f"  Near start:  "
            f"{boundary_b.near_start}"
        )

        print(
            f"  Near end:    "
            f"{boundary_b.near_end}"
        )

        print(
            f"  Interior:    "
            f"{boundary_b.interior}"
        )

        # ------------------------------------------------------------
        # Exact fingerprint multiplicity
        # ------------------------------------------------------------

        print()
        print("Exact Fingerprint Multiplicity")
        print("-" * 72)

        print(
            "Fingerprints with count differences: "
            f"{len(differences):>10}"
        )

        print(
            "Extra exact observations at A:       "
            f"{extra_at_a:>10}"
        )

        print(
            "Extra exact observations at B:       "
            f"{extra_at_b:>10}"
        )

        # ------------------------------------------------------------
        # TCP sequence-range reconciliation
        # ------------------------------------------------------------

        print()
        print("TCP Sequence-Range Reconciliation")
        print("-" * 72)

        print(
            f"Reconciled A observations: "
            f"{ranges.reconciled_a_count:>10}"
        )

        print(
            f"Reconciled B observations: "
            f"{ranges.reconciled_b_count:>10}"
        )

        print(
            f"Unresolved A observations: "
            f"{ranges.unresolved_a_count:>10}"
        )

        print(
            f"Unresolved B observations: "
            f"{ranges.unresolved_b_count:>10}"
        )

        # ------------------------------------------------------------
        # Reordering
        # ------------------------------------------------------------

        print()
        print("Cross-Capture Reordering")
        print("-" * 72)

        print(
            f"Directional TCP flows analyzed: "
            f"{reordering.flows_analyzed}"
        )

        print(
            f"Matched packets analyzed:       "
            f"{reordering.matched_packets}"
        )

        print(
            f"Packets with rank change:        "
            f"{reordering.packets_with_rank_change}"
        )

        print(
            f"Rank-change rate:                "
            f"{reordering.rank_change_rate * 100:.3f}%"
        )

        print(
            f"Ordering inversions:             "
            f"{reordering.inversion_count}"
        )

        reordered_flows = [
            result
            for result in reordering.flow_results
            if result.inversion_count > 0
        ]

        if reordered_flows:
            print()
            print("Flows with observed order changes:")

            for result in reordered_flows[:10]:
                print(
                    f"  "
                    f"{result.flow.src_ip}:"
                    f"{result.flow.src_port}"
                    f" -> "
                    f"{result.flow.dst_ip}:"
                    f"{result.flow.dst_port}"
                    f" | packets="
                    f"{result.matched_packets}"
                    f" rank_changed="
                    f"{result.packets_with_rank_change}"
                    f" inversions="
                    f"{result.inversion_count}"
                )

        # ------------------------------------------------------------
        # Interpretation guardrails
        # ------------------------------------------------------------

        print()
        print("Interpretation")
        print("-" * 72)

        print(
            "Exact unmatched observations are not automatically "
            "classified as packet loss or duplication."
        )

        print(
            "Sequence-range reconciliation accounts for some "
            "segmentation/coalescing differences between capture points."
        )

        print(
            "Interior unresolved observations are generally stronger "
            "diagnostic evidence than capture-boundary observations."
        )

        print(
            "Observed timestamp deltas are not assumed to be true "
            "one-way network delay unless capture clocks are aligned."
        )

        # ------------------------------------------------------------
        # Sample unresolved packets
        # ------------------------------------------------------------

        if ranges.unresolved_a:
            print()
            print("Sample unresolved observations at A")
            print("-" * 72)

            for packet in ranges.unresolved_a[:10]:
                print(
                    f"frame={packet.frame_number} "
                    f"time={packet.timestamp:.6f} "
                    f"{packet.src_ip}:"
                    f"{packet.src_port} -> "
                    f"{packet.dst_ip}:"
                    f"{packet.dst_port} "
                    f"seq={packet.tcp_seq} "
                    f"ack={packet.tcp_ack} "
                    f"len={packet.payload_length}"
                )

        if ranges.unresolved_b:
            print()
            print("Sample unresolved observations at B")
            print("-" * 72)

            for packet in ranges.unresolved_b[:10]:
                print(
                    f"frame={packet.frame_number} "
                    f"time={packet.timestamp:.6f} "
                    f"{packet.src_ip}:"
                    f"{packet.src_port} -> "
                    f"{packet.dst_ip}:"
                    f"{packet.dst_port} "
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
    compare_parser.add_argument(
    "--json-output",
    type=Path,
    default=None,
    help=(
        "Write deterministic WireBond findings "
        "and analysis measurements to JSON."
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
