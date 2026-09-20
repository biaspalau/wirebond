"""Analysis configuration for WireBond."""

from __future__ import annotations

from dataclasses import dataclass
from ipaddress import IPv4Address, IPv6Address, ip_address


def validate_ip(value: str) -> str:
    """Validate and normalize an IPv4 or IPv6 address.

    Args:
        value: User-provided IP address.

    Returns:
        Canonical string representation of the address.

    Raises:
        ValueError: If the supplied value is not a valid IP address.
    """
    try:
        return str(ip_address(value))
    except ValueError as exc:
        raise ValueError(f"Invalid IP address: {value}") from exc


@dataclass(frozen=True)
class AnalysisConfig:
    """Configuration controlling the scope of a WireBond analysis."""

    target_ip: str | None = None

    def __post_init__(self) -> None:
        if self.target_ip is not None:
            normalized = validate_ip(self.target_ip)
            object.__setattr__(self, "target_ip", normalized)

    @property
    def scope(self) -> str:
        """Return a human-readable analysis scope."""
        return "host" if self.target_ip else "global"

    @property
    def display_filter(self) -> str | None:
        """Return the TShark display filter for the selected host."""
        if self.target_ip is None:
            return None

        address: IPv4Address | IPv6Address = ip_address(self.target_ip)

        if address.version == 4:
            return f"ip.addr == {address}"

        return f"ipv6.addr == {address}"
