"""Host-oriented packet summary logic."""

from __future__ import annotations

from dataclasses import dataclass, field

from wirebond.models import PacketRecord


@dataclass
class HostSummary:
    """Summary of packets in the current analysis scope."""

    packet_count: int = 0
    tcp_packets: int = 0
    udp_packets: int = 0
    icmp_packets: int = 0
    other_packets: int = 0

    peers: set[str] = field(default_factory=set)

    tcp_connections: int = 0

    retransmissions: int = 0
    fast_retransmissions: int = 0
    out_of_order: int = 0
    duplicate_acks: int = 0
    lost_segments: int = 0
    zero_windows: int = 0
    window_full: int = 0
    resets: int = 0


def _tcp_reset(packet: PacketRecord) -> bool:
    """Return True when the TCP RST flag is present."""
    if packet.protocol != "TCP" or not packet.tcp_flags:
        return False

    try:
        flags = int(packet.tcp_flags, 0)
    except ValueError:
        return False

    return bool(flags & 0x04)


def _connection_key(
    packet: PacketRecord,
) -> tuple[tuple[str, int], tuple[str, int]] | None:
    """Create a direction-independent TCP connection key."""
    if (
        packet.protocol != "TCP"
        or packet.src_ip is None
        or packet.dst_ip is None
        or packet.src_port is None
        or packet.dst_port is None
    ):
        return None

    endpoint_a = (packet.src_ip, packet.src_port)
    endpoint_b = (packet.dst_ip, packet.dst_port)

    return tuple(sorted((endpoint_a, endpoint_b)))  # type: ignore[return-value]


def build_host_summary(
    packets: list[PacketRecord],
    *,
    target_ip: str | None = None,
) -> HostSummary:
    """Build a summary from normalized packets."""
    summary = HostSummary(packet_count=len(packets))
    connections: set[tuple[tuple[str, int], tuple[str, int]]] = set()

    for packet in packets:
        if packet.protocol == "TCP":
            summary.tcp_packets += 1
        elif packet.protocol == "UDP":
            summary.udp_packets += 1
        elif packet.protocol == "ICMP":
            summary.icmp_packets += 1
        else:
            summary.other_packets += 1

        if target_ip:
            if packet.src_ip == target_ip and packet.dst_ip:
                summary.peers.add(packet.dst_ip)
            elif packet.dst_ip == target_ip and packet.src_ip:
                summary.peers.add(packet.src_ip)

        key = _connection_key(packet)

        if key:
            connections.add(key)

        attributes = packet.attributes

        summary.retransmissions += int(
            bool(attributes.get("tcp_retransmission"))
        )
        summary.fast_retransmissions += int(
            bool(attributes.get("tcp_fast_retransmission"))
        )
        summary.out_of_order += int(
            bool(attributes.get("tcp_out_of_order"))
        )
        summary.duplicate_acks += int(
            bool(attributes.get("tcp_duplicate_ack"))
        )
        summary.lost_segments += int(
            bool(attributes.get("tcp_lost_segment"))
        )
        summary.zero_windows += int(
            bool(attributes.get("tcp_zero_window"))
        )
        summary.window_full += int(
            bool(attributes.get("tcp_window_full"))
        )

        if _tcp_reset(packet):
            summary.resets += 1

    summary.tcp_connections = len(connections)

    return summary
