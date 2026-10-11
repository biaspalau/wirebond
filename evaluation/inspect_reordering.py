"""Inspect WireBond reordering evidence at flow level.

This script is diagnostic only.

It does not modify findings, rankings, or production analysis behavior.

Purpose:
    Determine why reordering findings appear in scenarios where
    reordering was not the configured primary impairment.
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from wirebond.analysis.matching import compare_packets
from wirebond.analysis.reordering import detect_reordering
from wirebond.config import AnalysisConfig
from wirebond.ingest.tshark import TsharkReader


def packet_has_payload(match) -> bool:
    """Return True when the Capture A TCP packet carries payload."""

    payload_length = (
        match.packet_a.payload_length
        or 0
    )

    return payload_length > 0


def print_reordering_summary(
    title: str,
    summary,
) -> None:
    """Print compact reordering statistics for one packet subset."""

    print()
    print(title)
    print("-" * 88)

    print(
        f"Flows analyzed:           "
        f"{summary.flows_analyzed}"
    )

    print(
        f"Matched packets analyzed: "
        f"{summary.matched_packets}"
    )

    print(
        f"Rank-changed packets:     "
        f"{summary.packets_with_rank_change}"
    )

    print(
        f"Rank-change rate:         "
        f"{summary.rank_change_rate * 100:.4f}%"
    )

    print(
        f"Ordering inversions:      "
        f"{summary.inversion_count}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Inspect cross-capture reordering evidence "
            "without changing WireBond findings."
        )
    )

    parser.add_argument(
        "capture_a",
        type=Path,
    )

    parser.add_argument(
        "capture_b",
        type=Path,
    )

    parser.add_argument(
        "--ip",
        default=None,
    )

    args = parser.parse_args()

    reader = TsharkReader()

    config = AnalysisConfig(
        target_ip=args.ip
    )

    packets_a = list(
        reader.read_packets(
            args.capture_a,
            capture_id="capture_a",
            config=config,
        )
    )

    packets_b = list(
        reader.read_packets(
            args.capture_b,
            capture_id="capture_b",
            config=config,
        )
    )

    comparison = compare_packets(
        packets_a,
        packets_b,
    )

    reordering = detect_reordering(
        comparison.matched
    )

    print()
    print("=" * 88)
    print("Reordering Diagnostic")
    print("=" * 88)

    print(
        f"Exact matched packets: "
        f"{comparison.matched_count}"
    )

    # ------------------------------------------------------------
    # Fingerprint multiplicity
    # ------------------------------------------------------------

    fingerprint_counts = Counter(
        match.fingerprint
        for match in comparison.matched
    )

    unique_matches = sum(
        count
        for count in fingerprint_counts.values()
        if count == 1
    )

    ambiguous_matches = sum(
        count
        for count in fingerprint_counts.values()
        if count > 1
    )

    repeated_fingerprints = sum(
        1
        for count in fingerprint_counts.values()
        if count > 1
    )

    print()
    print("Fingerprint Identity")
    print("-" * 88)

    print(
        f"Unique-fingerprint matches:      "
        f"{unique_matches}"
    )

    print(
        f"Ambiguous/repeated matches:      "
        f"{ambiguous_matches}"
    )

    print(
        f"Repeated fingerprint identities: "
        f"{repeated_fingerprints}"
    )

    if comparison.matched_count:
        ambiguous_rate = (
            ambiguous_matches
            / comparison.matched_count
            * 100
        )
    else:
        ambiguous_rate = 0.0

    print(
        f"Ambiguous match fraction:        "
        f"{ambiguous_rate:.3f}%"
    )

    # ------------------------------------------------------------
    # Aggregate reordering
    # ------------------------------------------------------------

    print()
    print("Aggregate Reordering")
    print("-" * 88)

    print(
        f"Flows analyzed:                  "
        f"{reordering.flows_analyzed}"
    )

    print(
        f"Matched packets analyzed:        "
        f"{reordering.matched_packets}"
    )

    print(
        f"Packets with rank change:        "
        f"{reordering.packets_with_rank_change}"
    )

    print(
        f"Rank-change rate:                "
        f"{reordering.rank_change_rate * 100:.4f}%"
    )

    print(
        f"Ordering inversions:             "
        f"{reordering.inversion_count}"
    )

    # ------------------------------------------------------------
    # Payload-bearing versus ACK/control packet composition
    # ------------------------------------------------------------

    payload_matches = [
        match
        for match in comparison.matched
        if packet_has_payload(match)
    ]

    control_matches = [
        match
        for match in comparison.matched
        if not packet_has_payload(match)
    ]

    print()
    print("TCP Payload Composition")
    print("-" * 88)

    print(
        f"Payload-bearing exact matches: "
        f"{len(payload_matches)}"
    )

    print(
        f"ACK/control exact matches:      "
        f"{len(control_matches)}"
    )

    if comparison.matched_count:
        payload_fraction = (
            len(payload_matches)
            / comparison.matched_count
            * 100
        )

        control_fraction = (
            len(control_matches)
            / comparison.matched_count
            * 100
        )
    else:
        payload_fraction = 0.0
        control_fraction = 0.0

    print(
        f"Payload-bearing fraction:       "
        f"{payload_fraction:.3f}%"
    )

    print(
        f"ACK/control fraction:           "
        f"{control_fraction:.3f}%"
    )

    # ------------------------------------------------------------
    # Run the same reordering detector separately on payload-bearing
    # and ACK/control subsets.
    #
    # This tells us whether observed rank changes are concentrated in
    # data packets or in control traffic.
    # ------------------------------------------------------------

    payload_reordering = detect_reordering(
        payload_matches
    )

    control_reordering = detect_reordering(
        control_matches
    )

    print_reordering_summary(
        "Payload-Bearing Reordering",
        payload_reordering,
    )

    print_reordering_summary(
        "ACK/Control Reordering",
        control_reordering,
    )

    # ------------------------------------------------------------
    # Flows containing inversions
    # ------------------------------------------------------------

    affected = [
        result
        for result in reordering.flow_results
        if result.inversion_count > 0
    ]

    affected.sort(
        key=lambda result: (
            result.inversion_count,
            result.packets_with_rank_change,
        ),
        reverse=True,
    )

    print()
    print("Flows With Reordering Evidence")
    print("-" * 88)

    if not affected:
        print(
            "No flows contain ordering inversions."
        )

        return 0

    print(
        f"Affected flows: "
        f"{len(affected)}"
    )

    print()

    for index, result in enumerate(
        affected,
        start=1,
    ):
        flow = result.flow

        print(
            f"{index}. "
            f"{flow.src_ip}:{flow.src_port}"
            f" -> "
            f"{flow.dst_ip}:{flow.dst_port}"
        )

        # tcp_stream may or may not currently be part of the
        # FlowDirectionKey implementation.
        stream = getattr(
            flow,
            "tcp_stream",
            None,
        )

        print(
            f"   tcp_stream: "
            f"{stream}"
        )

        print(
            f"   matched packets: "
            f"{result.matched_packets}"
        )

        print(
            f"   rank-changed packets: "
            f"{result.packets_with_rank_change}"
        )

        print(
            f"   rank-change rate: "
            f"{result.rank_change_rate * 100:.4f}%"
        )

        print(
            f"   inversions: "
            f"{result.inversion_count}"
        )

    # ------------------------------------------------------------
    # Payload-bearing flows containing inversions
    # ------------------------------------------------------------

    payload_affected = [
        result
        for result in payload_reordering.flow_results
        if result.inversion_count > 0
    ]

    payload_affected.sort(
        key=lambda result: (
            result.inversion_count,
            result.packets_with_rank_change,
        ),
        reverse=True,
    )

    print()
    print("Payload-Bearing Flows With Reordering Evidence")
    print("-" * 88)

    if not payload_affected:
        print(
            "No payload-bearing flows contain ordering inversions."
        )
    else:
        print(
            f"Affected payload flows: "
            f"{len(payload_affected)}"
        )

        print()

        for index, result in enumerate(
            payload_affected,
            start=1,
        ):
            flow = result.flow

            print(
                f"{index}. "
                f"{flow.src_ip}:{flow.src_port}"
                f" -> "
                f"{flow.dst_ip}:{flow.dst_port}"
            )

            print(
                f"   matched packets: "
                f"{result.matched_packets}"
            )

            print(
                f"   rank-changed packets: "
                f"{result.packets_with_rank_change}"
            )

            print(
                f"   rank-change rate: "
                f"{result.rank_change_rate * 100:.4f}%"
            )

            print(
                f"   inversions: "
                f"{result.inversion_count}"
            )

    # ------------------------------------------------------------
    # ACK/control flows containing inversions
    # ------------------------------------------------------------

    control_affected = [
        result
        for result in control_reordering.flow_results
        if result.inversion_count > 0
    ]

    control_affected.sort(
        key=lambda result: (
            result.inversion_count,
            result.packets_with_rank_change,
        ),
        reverse=True,
    )

    print()
    print("ACK/Control Flows With Reordering Evidence")
    print("-" * 88)

    if not control_affected:
        print(
            "No ACK/control flows contain ordering inversions."
        )
    else:
        print(
            f"Affected ACK/control flows: "
            f"{len(control_affected)}"
        )

        print()

        for index, result in enumerate(
            control_affected,
            start=1,
        ):
            flow = result.flow

            print(
                f"{index}. "
                f"{flow.src_ip}:{flow.src_port}"
                f" -> "
                f"{flow.dst_ip}:{flow.dst_port}"
            )

            print(
                f"   matched packets: "
                f"{result.matched_packets}"
            )

            print(
                f"   rank-changed packets: "
                f"{result.packets_with_rank_change}"
            )

            print(
                f"   rank-change rate: "
                f"{result.rank_change_rate * 100:.4f}%"
            )

            print(
                f"   inversions: "
                f"{result.inversion_count}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
