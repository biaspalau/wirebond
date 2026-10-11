"""Normalized analysis snapshot used by the WireBond findings engine.

The packet-analysis layer produces several different result objects:
matching statistics, boundary classifications, timing statistics,
reordering results, and sequence-range reconciliation results.

The findings engine should not depend directly on those low-level
implementation classes.

Instead, this module defines a compact, stable representation of the
measurements needed for diagnosis.

This separation gives WireBond three distinct layers:

    packet observations
        ↓
    deterministic analysis
        ↓
    ComparisonAnalysisSnapshot
        ↓
    diagnostic findings

The snapshot contains measurements only. It does not contain conclusions
such as "packet loss occurred."
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DirectionSnapshot:
    """Summary of one directional IP path.

    Example:

        10.10.1.2 -> 10.10.2.2

    Directional statistics matter because a path impairment may affect
    client-to-server packets while reverse ACK traffic remains almost
    unaffected.

    A global timing statistic can therefore hide a real directional fault.
    """

    src_ip: str
    dst_ip: str

    matched: int
    only_a: int
    only_b: int

    median_delta_ms: float | None


@dataclass(frozen=True)
class ComparisonAnalysisSnapshot:
    """Normalized deterministic measurements for a dual-PCAP comparison.

    This object deliberately contains measurements rather than diagnostic
    conclusions.

    For example:

        interior_unresolved_a = 27

    is an observation.

    It is NOT equivalent to:

        "27 packets were lost"

    The findings engine evaluates these measurements later.
    """

    # ------------------------------------------------------------
    # Capture identity
    # ------------------------------------------------------------

    capture_a: str
    capture_b: str

    target_ip: str | None

    # ------------------------------------------------------------
    # Exact packet correlation
    # ------------------------------------------------------------

    exact_matched: int
    exact_only_a: int
    exact_only_b: int

    eligible_a: int
    eligible_b: int

    # ------------------------------------------------------------
    # Segmentation-aware reconciliation
    # ------------------------------------------------------------
    #
    # These counts represent observations that remain unexplained after
    # exact matching AND TCP sequence-range reconciliation.
    #
    # These are stronger diagnostic inputs than raw exact-only counts.

    unresolved_a: int
    unresolved_b: int

    reconciled_a: int
    reconciled_b: int

    # ------------------------------------------------------------
    # Capture-boundary classification
    # ------------------------------------------------------------

    interior_unresolved_a: int
    interior_unresolved_b: int

    boundary_unresolved_a: int
    boundary_unresolved_b: int

    # ------------------------------------------------------------
    # Timing statistics
    # ------------------------------------------------------------

    median_delta_ms: float | None
    mean_delta_ms: float | None
    stddev_delta_ms: float | None

    p25_delta_ms: float | None
    p75_delta_ms: float | None
    p95_delta_ms: float | None

    iqr_delta_ms: float | None

    min_delta_ms: float | None
    max_delta_ms: float | None

    # ------------------------------------------------------------
    # Reordering
    # ------------------------------------------------------------

    reordered_packets: int
    reordering_inversions: int

    # Stronger data-path ordering evidence calculated only from
    # payload-bearing matched TCP packets.
    payload_reordering_matched: int
    payload_reordered_packets: int
    payload_reordering_inversions: int

    # Retained as diagnostic context. ACK/control ordering changes can
    # occur as a secondary TCP effect and should not independently
    # establish packet reordering.
    control_reordering_inversions: int

    # ------------------------------------------------------------
    # Directional measurements
    # ------------------------------------------------------------

    directions: tuple[DirectionSnapshot, ...] = ()
