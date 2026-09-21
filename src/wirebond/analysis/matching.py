"""Cross-capture packet correlation for WireBond."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from statistics import median

from wirebond.analysis.fingerprints import packet_fingerprint
from wirebond.models import (
    MatchedPacket,
    PacketComparisonResult,
    PacketFingerprint,
    PacketRecord,
)


@dataclass(frozen=True)
class MatchingConfig:
    """Configuration controlling packet correlation."""

    # Maximum permitted B timestamp minus A timestamp for a direct match.
    #
    # This protects against incorrectly pairing the same fingerprint from a
    # much later occurrence.
    max_forward_seconds: float = 5.0

    # Small negative tolerance allows capture timestamp jitter or tiny clock
    # differences. For the controlled namespace lab both captures share the
    # same host clock, so this should normally be near zero.
    max_backward_seconds: float = 0.010


def _group_packets(
    packets: list[PacketRecord],
) -> tuple[
    dict[PacketFingerprint, list[PacketRecord]],
    list[PacketRecord],
]:
    """Group eligible packets by fingerprint.

    A list is deliberately retained for each fingerprint. Never collapse
    multiple packets into a single dictionary value because legitimate
    retransmissions, duplicate packets, and repeated ACKs may share a
    fingerprint.

    Returns:
        Tuple containing:
            fingerprint -> ordered candidate list
            packets not eligible for matching
    """
    groups: dict[PacketFingerprint, list[PacketRecord]] = defaultdict(list)
    skipped: list[PacketRecord] = []

    for packet in packets:
        fingerprint = packet_fingerprint(packet)

        if fingerprint is None:
            skipped.append(packet)
            continue

        groups[fingerprint].append(packet)

    for candidates in groups.values():
        candidates.sort(
            key=lambda packet: (
                packet.timestamp,
                packet.frame_number,
            )
        )

    return dict(groups), skipped


def _choose_candidate(
    packet_a: PacketRecord,
    candidates_b: list[PacketRecord],
    used_indices: set[int],
    config: MatchingConfig,
) -> int | None:
    """Choose the best unused B candidate for one A packet.

    Candidate preference:
      1. Must be unused.
      2. Must fall within the allowed timestamp window.
      3. Prefer the smallest absolute timestamp difference.
      4. Break ties using earlier capture-B frame number.

    The function returns the candidate's list index rather than the packet
    itself so that repeated equal fingerprints can be consumed exactly once.
    """
    best_index: int | None = None
    best_score: tuple[float, int] | None = None

    for index, packet_b in enumerate(candidates_b):
        if index in used_indices:
            continue

        delta = packet_b.timestamp - packet_a.timestamp

        if delta < -config.max_backward_seconds:
            continue

        if delta > config.max_forward_seconds:
            continue

        score = (
            abs(delta),
            packet_b.frame_number,
        )

        if best_score is None or score < best_score:
            best_index = index
            best_score = score

    return best_index


def compare_packets(
    packets_a: list[PacketRecord],
    packets_b: list[PacketRecord],
    *,
    config: MatchingConfig | None = None,
) -> PacketComparisonResult:
    """Correlate eligible packets between Capture A and Capture B."""
    match_config = config or MatchingConfig()

    groups_a, skipped_a = _group_packets(packets_a)
    groups_b, skipped_b = _group_packets(packets_b)

    result = PacketComparisonResult(
        eligible_a=sum(len(group) for group in groups_a.values()),
        eligible_b=sum(len(group) for group in groups_b.values()),
        skipped_a=len(skipped_a),
        skipped_b=len(skipped_b),
    )

    used_b: dict[PacketFingerprint, set[int]] = defaultdict(set)

    # Process A in true capture order, not dictionary order.
    eligible_packets_a = [
        packet
        for packet in packets_a
        if packet_fingerprint(packet) is not None
    ]

    eligible_packets_a.sort(
        key=lambda packet: (
            packet.timestamp,
            packet.frame_number,
        )
    )

    for packet_a in eligible_packets_a:
        fingerprint = packet_fingerprint(packet_a)

        if fingerprint is None:
            continue

        candidates_b = groups_b.get(fingerprint, [])

        candidate_index = _choose_candidate(
            packet_a,
            candidates_b,
            used_b[fingerprint],
            match_config,
        )

        if candidate_index is None:
            result.only_a.append(packet_a)
            continue

        packet_b = candidates_b[candidate_index]
        used_b[fingerprint].add(candidate_index)

        transit_time = packet_b.timestamp - packet_a.timestamp

        result.matched.append(
            MatchedPacket(
                fingerprint=fingerprint,
                packet_a=packet_a,
                packet_b=packet_b,
                transit_time_seconds=transit_time,
                attributes={
                    "frame_a": packet_a.frame_number,
                    "frame_b": packet_b.frame_number,
                },
            )
        )

    # Any eligible B observation not consumed by matching belongs to only_b.
    for fingerprint, candidates_b in groups_b.items():
        consumed = used_b[fingerprint]

        for index, packet_b in enumerate(candidates_b):
            if index not in consumed:
                result.only_b.append(packet_b)

    result.only_a.sort(
        key=lambda packet: (
            packet.timestamp,
            packet.frame_number,
        )
    )

    result.only_b.sort(
        key=lambda packet: (
            packet.timestamp,
            packet.frame_number,
        )
    )

    transit_times = [
        match.transit_time_seconds
        for match in result.matched
        if match.transit_time_seconds is not None
    ]

    if transit_times:
        result.attributes["median_timestamp_delta_seconds"] = median(
            transit_times
        )

        result.attributes["min_timestamp_delta_seconds"] = min(
            transit_times
        )

        result.attributes["max_timestamp_delta_seconds"] = max(
            transit_times
        )

    return result

def fingerprint_counts(
    packets: list[PacketRecord],
) -> dict[PacketFingerprint, int]:
    """Count how often each eligible fingerprint occurs."""
    counts: dict[PacketFingerprint, int] = defaultdict(int)

    for packet in packets:
        fingerprint = packet_fingerprint(packet)

        if fingerprint is not None:
            counts[fingerprint] += 1

    return dict(counts)

def fingerprint_count_differences(
    packets_a: list[PacketRecord],
    packets_b: list[PacketRecord],
) -> dict[PacketFingerprint, tuple[int, int]]:
    """Return fingerprints whose observation counts differ across captures."""
    counts_a = fingerprint_counts(packets_a)
    counts_b = fingerprint_counts(packets_b)

    differences: dict[
        PacketFingerprint,
        tuple[int, int],
    ] = {}

    fingerprints = set(counts_a) | set(counts_b)

    for fingerprint in fingerprints:
        count_a = counts_a.get(fingerprint, 0)
        count_b = counts_b.get(fingerprint, 0)

        if count_a != count_b:
            differences[fingerprint] = (
                count_a,
                count_b,
            )

    return differences
