"""Cross-capture packet ordering analysis."""

from __future__ import annotations

from dataclasses import dataclass

from wirebond.models import MatchedPacket


@dataclass(frozen=True)
class ReorderingObservation:
    """Evidence that matched packets changed order between captures."""

    previous_frame_a: int
    current_frame_a: int
    previous_frame_b: int
    current_frame_b: int


def detect_reordering(
    matched_packets: list[MatchedPacket],
) -> list[ReorderingObservation]:
    """Detect relative frame-order reversals across matched packet pairs.

    Matched packets are first ordered by Capture A frame number. If the
    corresponding Capture B frame numbers decrease, at least one ordering
    inversion occurred between the observation points.

    This provides cross-capture ordering evidence without depending on
    Wireshark's local tcp.analysis.out_of_order heuristic.
    """
    valid_matches = [
        match
        for match in matched_packets
        if match.packet_a is not None
        and match.packet_b is not None
    ]

    valid_matches.sort(
        key=lambda match: match.packet_a.frame_number
    )

    observations: list[ReorderingObservation] = []

    for previous, current in zip(
        valid_matches,
        valid_matches[1:],
        strict=False,
    ):
        previous_a = previous.packet_a
        previous_b = previous.packet_b
        current_a = current.packet_a
        current_b = current.packet_b

        if (
            previous_a is None
            or previous_b is None
            or current_a is None
            or current_b is None
        ):
            continue

        if current_b.frame_number < previous_b.frame_number:
            observations.append(
                ReorderingObservation(
                    previous_frame_a=previous_a.frame_number,
                    current_frame_a=current_a.frame_number,
                    previous_frame_b=previous_b.frame_number,
                    current_frame_b=current_b.frame_number,
                )
            )

    return observations
