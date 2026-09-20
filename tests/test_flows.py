"""Tests for WireBond flow reconstruction."""

from wirebond.analysis.flows import reconstruct_conversations
from wirebond.models import PacketRecord


def test_bidirectional_tcp_packets_share_conversation() -> None:
    packets = [
        PacketRecord(
            frame_number=1,
            timestamp=1.0,
            capture_id="test",
            src_ip="10.10.1.2",
            dst_ip="10.10.2.2",
            protocol="TCP",
            src_port=50000,
            dst_port=8080,
        ),
        PacketRecord(
            frame_number=2,
            timestamp=1.1,
            capture_id="test",
            src_ip="10.10.2.2",
            dst_ip="10.10.1.2",
            protocol="TCP",
            src_port=8080,
            dst_port=50000,
        ),
    ]

    conversations = reconstruct_conversations(packets)

    assert len(conversations) == 1
    assert len(conversations[0].packets) == 2


def test_different_tcp_sessions_are_separate() -> None:
    packets = [
        PacketRecord(
            frame_number=1,
            timestamp=1.0,
            capture_id="test",
            src_ip="10.10.1.2",
            dst_ip="10.10.2.2",
            protocol="TCP",
            src_port=50000,
            dst_port=8080,
        ),
        PacketRecord(
            frame_number=2,
            timestamp=2.0,
            capture_id="test",
            src_ip="10.10.1.2",
            dst_ip="10.10.2.2",
            protocol="TCP",
            src_port=50001,
            dst_port=8080,
        ),
    ]

    conversations = reconstruct_conversations(packets)

    assert len(conversations) == 2
