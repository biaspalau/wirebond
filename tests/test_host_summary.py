"""Tests for host-oriented packet summaries."""

from wirebond.analysis.host_summary import build_host_summary
from wirebond.models import PacketRecord


def test_host_summary_counts_protocols() -> None:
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
            src_ip="10.10.2.2",
            dst_ip="10.10.1.2",
            protocol="TCP",
            src_port=8080,
            dst_port=50000,
            attributes={"tcp_retransmission": True},
        ),
        PacketRecord(
            frame_number=3,
            timestamp=3.0,
            capture_id="test",
            src_ip="10.10.1.2",
            dst_ip="10.10.2.2",
            protocol="ICMP",
        ),
    ]

    summary = build_host_summary(
        packets,
        target_ip="10.10.2.2",
    )

    assert summary.packet_count == 3
    assert summary.tcp_packets == 2
    assert summary.icmp_packets == 1
    assert summary.retransmissions == 1
    assert "10.10.1.2" in summary.peers


def test_bidirectional_tcp_packets_form_one_connection() -> None:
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

    summary = build_host_summary(packets)

    assert summary.tcp_connections == 1


def test_tcp_reset_count() -> None:
    packet = PacketRecord(
        frame_number=1,
        timestamp=1.0,
        capture_id="test",
        protocol="TCP",
        tcp_flags="0x0004",
    )

    summary = build_host_summary([packet])

    assert summary.resets == 1
