from wirebond.models import (
    CaptureMetadata,
    CapturePoint,
    ComparisonSession,
    Evidence,
    Finding,
    FindingCategory,
    FlowKey,
    MatchedPacket,
    PacketFingerprint,
    PacketRecord,
    ProtocolLayer,
    Severity,
)


def test_create_flow_key():
    flow = FlowKey(
        protocol="TCP",
        src_ip="10.0.0.1",
        src_port=50000,
        dst_ip="10.0.0.2",
        dst_port=443,
    )

    assert flow.protocol == "TCP"
    assert flow.dst_port == 443


def test_create_capture_point():
    capture_point = CapturePoint(
        capture_id="A",
        name="CLIENT_EDGE",
        location="Client side",
        interface="eth0",
    )

    assert capture_point.capture_id == "A"
    assert capture_point.name == "CLIENT_EDGE"
    assert capture_point.interface == "eth0"


def test_create_capture_metadata():
    capture_point = CapturePoint(
        capture_id="A",
        name="CLIENT_EDGE",
    )

    metadata = CaptureMetadata(
        capture_id="A",
        file_path="client.pcapng",
        capture_point=capture_point,
        packet_count=1000,
    )

    assert metadata.file_path == "client.pcapng"
    assert metadata.packet_count == 1000
    assert metadata.capture_point.name == "CLIENT_EDGE"


def test_create_protocol_layers():
    layers = [
        ProtocolLayer(
            name="Ethernet",
            index=0,
        ),
        ProtocolLayer(
            name="IPv6",
            index=1,
            fields={
                "src": "2001:db8::1",
                "dst": "2001:db8::2",
            },
        ),
        ProtocolLayer(
            name="IPv4",
            index=2,
            fields={
                "src": "10.0.0.1",
                "dst": "10.0.0.2",
            },
        ),
        ProtocolLayer(
            name="TCP",
            index=3,
        ),
    ]

    assert len(layers) == 4
    assert layers[1].name == "IPv6"
    assert layers[2].name == "IPv4"


def test_packet_record_contains_capture_and_layers():
    layers = [
        ProtocolLayer(
            name="Ethernet",
            index=0,
        ),
        ProtocolLayer(
            name="IPv4",
            index=1,
        ),
        ProtocolLayer(
            name="TCP",
            index=2,
        ),
    ]

    packet = PacketRecord(
        frame_number=100,
        timestamp=12.5,
        capture_id="A",
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        protocol="TCP",
        src_port=50000,
        dst_port=443,
        tcp_seq=1000,
        tcp_ack=2000,
        layers=layers,
    )

    assert packet.capture_id == "A"
    assert packet.frame_number == 100
    assert len(packet.layers) == 3
    assert packet.layers[-1].name == "TCP"


def test_create_packet_fingerprint():
    fingerprint = PacketFingerprint(
        protocol="TCP",
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        src_port=50000,
        dst_port=443,
        tcp_seq=1000,
        tcp_ack=2000,
        tcp_flags="PSH,ACK",
        payload_length=1448,
    )

    assert fingerprint.protocol == "TCP"
    assert fingerprint.tcp_seq == 1000
    assert fingerprint.payload_length == 1448


def test_create_matched_packet():
    fingerprint = PacketFingerprint(
        protocol="TCP",
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        src_port=50000,
        dst_port=443,
        tcp_seq=1000,
        tcp_ack=2000,
        payload_length=1448,
    )

    packet_a = PacketRecord(
        frame_number=10,
        timestamp=1.0,
        capture_id="A",
    )

    packet_b = PacketRecord(
        frame_number=20,
        timestamp=1.020,
        capture_id="B",
    )

    matched = MatchedPacket(
        fingerprint=fingerprint,
        packet_a=packet_a,
        packet_b=packet_b,
        transit_time_seconds=0.020,
    )

    assert matched.packet_a is not None
    assert matched.packet_b is not None
    assert matched.packet_a.capture_id == "A"
    assert matched.packet_b.capture_id == "B"
    assert matched.transit_time_seconds == 0.020


def test_create_comparison_session():
    point_a = CapturePoint(
        capture_id="A",
        name="CLIENT_EDGE",
    )

    point_b = CapturePoint(
        capture_id="B",
        name="SERVER_EDGE",
    )

    capture_a = CaptureMetadata(
        capture_id="A",
        file_path="client.pcapng",
        capture_point=point_a,
    )

    capture_b = CaptureMetadata(
        capture_id="B",
        file_path="server.pcapng",
        capture_point=point_b,
    )

    session = ComparisonSession(
        capture_a=capture_a,
        capture_b=capture_b,
        estimated_clock_offset_seconds=2.5,
    )

    assert session.capture_a.capture_id == "A"
    assert session.capture_b.capture_id == "B"
    assert session.estimated_clock_offset_seconds == 2.5
    assert session.matched_packets == []


def test_create_evidence():
    evidence = Evidence(
        evidence_id="E001",
        evidence_type="FAST_RETRANSMISSION",
        packet_numbers=[100],
        capture_ids=["A"],
        description="TCP fast retransmission observed",
    )

    assert evidence.evidence_id == "E001"
    assert evidence.packet_numbers == [100]
    assert evidence.capture_ids == ["A"]


def test_create_cross_capture_evidence():
    evidence = Evidence(
        evidence_id="E100",
        evidence_type="PACKET_MISSING_AT_B",
        packet_numbers=[120],
        capture_ids=["A", "B"],
        description="Packet observed at capture A but not capture B",
    )

    assert evidence.evidence_type == "PACKET_MISSING_AT_B"
    assert len(evidence.capture_ids) == 2


def test_create_finding():
    finding = Finding(
        finding_id="WB-001",
        category=FindingCategory.PACKET_LOSS,
        title="Probable packet loss",
        severity=Severity.HIGH,
        confidence=0.91,
        description="Multiple loss indicators were correlated.",
        evidence_ids=["E001", "E002"],
    )

    assert finding.confidence == 0.91
    assert finding.category == FindingCategory.PACKET_LOSS