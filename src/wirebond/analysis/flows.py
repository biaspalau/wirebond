"""Flow and conversation reconstruction."""

from __future__ import annotations

from dataclasses import dataclass, field

from wirebond.models import PacketRecord


@dataclass(frozen=True, order=True)
class Endpoint:
    """Network endpoint consisting of IP address and optional port."""

    ip: str
    port: int | None = None


@dataclass(frozen=True)
class ConversationKey:
    """Direction-independent conversation identifier."""

    protocol: str
    endpoint_a: Endpoint
    endpoint_b: Endpoint


@dataclass
class Conversation:
    """Packets belonging to one bidirectional conversation."""

    key: ConversationKey
    packets: list[PacketRecord] = field(default_factory=list)


def conversation_key(
    packet: PacketRecord,
) -> ConversationKey | None:
    """Construct a direction-independent key for a packet."""
    if (
        packet.src_ip is None
        or packet.dst_ip is None
        or packet.protocol is None
    ):
        return None

    endpoint_1 = Endpoint(
        ip=packet.src_ip,
        port=packet.src_port,
    )

    endpoint_2 = Endpoint(
        ip=packet.dst_ip,
        port=packet.dst_port,
    )

    endpoint_a, endpoint_b = sorted(
        (endpoint_1, endpoint_2)
    )

    return ConversationKey(
        protocol=packet.protocol,
        endpoint_a=endpoint_a,
        endpoint_b=endpoint_b,
    )


def reconstruct_conversations(
    packets: list[PacketRecord],
) -> list[Conversation]:
    """Group normalized packets into bidirectional conversations."""
    conversations: dict[ConversationKey, Conversation] = {}

    for packet in packets:
        key = conversation_key(packet)

        if key is None:
            continue

        conversation = conversations.setdefault(
            key,
            Conversation(key=key),
        )

        conversation.packets.append(packet)

    for conversation in conversations.values():
        conversation.packets.sort(
            key=lambda packet: (
                packet.timestamp,
                packet.frame_number,
            )
        )

    return list(conversations.values())
