from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Protocol(str, Enum):
    TCP = "TCP"
    UDP = "UDP"
    ICMP = "ICMP"
    DNS = "DNS"
    HTTP = "HTTP"
    OTHER = "OTHER"


class FindingCategory(str, Enum):
    LATENCY = "latency"
    PACKET_LOSS = "packet_loss"
    REORDERING = "reordering"
    TCP_HEALTH = "tcp_health"
    FLOW_CONTROL = "flow_control"
    MTU_FRAGMENTATION = "mtu_fragmentation"
    PATH_ANOMALY = "path_anomaly"
    SECURITY = "security"


class Severity(str, Enum):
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
class PacketRecord:
    frame_number: int
    timestamp: float

    src_ip: str | None = None
    dst_ip: str | None = None

    protocol: str | None = None

    src_port: int | None = None
    dst_port: int | None = None

    length: int | None = None
    ttl: int | None = None

    tcp_stream: int | None = None
    tcp_seq: int | None = None
    tcp_ack: int | None = None

    attributes: dict[str, Any] = field(default_factory=dict)


@dataclass
class Evidence:
    evidence_id: str
    evidence_type: str

    flow: FlowKey | None = None

    packet_numbers: list[int] = field(default_factory=list)

    start_time: float | None = None
    end_time: float | None = None

    description: str = ""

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