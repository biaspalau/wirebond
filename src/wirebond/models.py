from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Protocol(StrEnum):
    TCP = "TCP"
    UDP = "UDP"
    ICMP = "ICMP"
    DNS = "DNS"
    HTTP = "HTTP"
    BGP = "BGP"
    MPLS = "MPLS"
    IPV4 = "IPv4"
    IPV6 = "IPv6"
    OTHER = "OTHER"


class FindingCategory(StrEnum):
    LATENCY = "latency"
    PACKET_LOSS = "packet_loss"
    REORDERING = "reordering"
    TCP_HEALTH = "tcp_health"
    FLOW_CONTROL = "flow_control"
    MTU_FRAGMENTATION = "mtu_fragmentation"
    PATH_ANOMALY = "path_anomaly"
    SECURITY = "security"


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass(frozen=True)
class FlowKey:
    protocol: str
    src_ip: str
    src_port: int | None
    dst_ip: str
    dst_port: int | None


@dataclass
class CapturePoint:
    """
    Describes where a packet capture was collected.

    Examples:
        CLIENT_EDGE
        SERVER_EDGE
        CE_ROUTER
        PE_ROUTER
    """

    capture_id: str
    name: str

    location: str | None = None
    interface: str | None = None

    description: str | None = None

@dataclass
class AnalysisConfig:
    target_ip: str | None = None

@dataclass
class CaptureMetadata:
    """
    Metadata describing an entire packet capture.
    """

    capture_id: str
    file_path: str

    capture_point: CapturePoint

    start_time: float | None = None
    end_time: float | None = None

    clock_offset_seconds: float = 0.0

    packet_count: int | None = None

    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class ProtocolLayer:
    """
    Represents one protocol layer in the decoded packet stack.

    Example:

        Ethernet
        IPv6
        IPv4
        TCP
        MPLS
    """

    name: str
    index: int

    fields: dict[str, Any] = field(default_factory=dict)


@dataclass
class PacketRecord:
    """
    Normalized representation of a packet observed in a capture.
    """

    frame_number: int
    timestamp: float

    capture_id: str

    src_ip: str | None = None
    dst_ip: str | None = None

    protocol: str | None = None

    src_port: int | None = None
    dst_port: int | None = None

    length: int | None = None
    payload_length: int | None = None

    ttl: int | None = None
    hop_limit: int | None = None

    tcp_stream: int | None = None
    tcp_seq: int | None = None
    tcp_ack: int | None = None
    tcp_flags: str | None = None

    layers: list[ProtocolLayer] = field(default_factory=list)

    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class PacketFingerprint:
    """
    Packet identity used to correlate a packet across multiple captures.

    Timestamps and frame numbers are deliberately excluded because they
    may differ between observation points.
    """

    protocol: str

    src_ip: str | None
    dst_ip: str | None

    src_port: int | None
    dst_port: int | None

    tcp_seq: int | None = None
    tcp_ack: int | None = None
    tcp_flags: str | None = None

    payload_length: int | None = None

    ip_id: int | None = None


@dataclass
class MatchedPacket:
    """
    Represents the same logical packet observed at two capture points.

    packet_a or packet_b may be None when a packet exists in only one
    capture.
    """

    fingerprint: PacketFingerprint

    packet_a: PacketRecord | None = None
    packet_b: PacketRecord | None = None

    transit_time_seconds: float | None = None

    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class ComparisonSession:
    """
    Represents a dual-capture WireBond analysis session.
    """

    capture_a: CaptureMetadata
    capture_b: CaptureMetadata

    matched_packets: list[MatchedPacket] = field(default_factory=list)

    estimated_clock_offset_seconds: float | None = None

    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class PacketComparisonResult:
    """Result of packet-level correlation between two captures."""

    matched: list[MatchedPacket] = field(default_factory=list)
    only_a: list[PacketRecord] = field(default_factory=list)
    only_b: list[PacketRecord] = field(default_factory=list)

    eligible_a: int = 0
    eligible_b: int = 0

    skipped_a: int = 0
    skipped_b: int = 0

    attributes: dict[str, Any] = field(default_factory=dict)

    @property
    def matched_count(self) -> int:
        return len(self.matched)

    @property
    def only_a_count(self) -> int:
        return len(self.only_a)

    @property
    def only_b_count(self) -> int:
        return len(self.only_b)

    @property
    def match_rate_a(self) -> float:
        if self.eligible_a == 0:
            return 0.0

        return self.matched_count / self.eligible_a


@dataclass
class Evidence:
    evidence_id: str
    evidence_type: str

    flow: FlowKey | None = None

    packet_numbers: list[int] = field(default_factory=list)

    start_time: float | None = None
    end_time: float | None = None

    description: str = ""

    capture_ids: list[str] = field(default_factory=list)

    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class Finding:
    finding_id: str

    category: FindingCategory
    title: str

    severity: Severity
    confidence: float

    description: str

    flow: FlowKey | None = None

    evidence_ids: list[str] = field(default_factory=list)

    alternative_causes: list[str] = field(default_factory=list)

    wireshark_filter: str | None = None
