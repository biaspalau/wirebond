"""Packet fingerprint generation for WireBond correlation."""

from __future__ import annotations

from wirebond.models import PacketFingerprint, PacketRecord


def packet_fingerprint(
    packet: PacketRecord,
) -> PacketFingerprint | None:
    """Create a stable TCP packet fingerprint.

    The initial matcher intentionally supports TCP packets only.

    Fields such as timestamps, frame numbers, TTL, DSCP, and capture ID are
    excluded because they may differ between observation points.

    IPv4 ID is included when available because it helps distinguish an
    original TCP segment from a later retransmission with the same sequence
    number and payload length.

    Args:
        packet: Normalized WireBond PacketRecord.

    Returns:
        PacketFingerprint for a supported packet, otherwise None.
    """
    if packet.protocol != "TCP":
        return None

    if packet.src_ip is None or packet.dst_ip is None:
        return None

    if packet.src_port is None or packet.dst_port is None:
        return None

    if packet.tcp_seq is None:
        return None

    ip_id = packet.attributes.get("ip_id")

    if not isinstance(ip_id, int):
        ip_id = None

    return PacketFingerprint(
        protocol="TCP",
        src_ip=packet.src_ip,
        dst_ip=packet.dst_ip,
        src_port=packet.src_port,
        dst_port=packet.dst_port,
        tcp_seq=packet.tcp_seq,
        tcp_ack=packet.tcp_ack,
        tcp_flags=packet.tcp_flags,
        payload_length=packet.payload_length,
        ip_id=ip_id,
    )
