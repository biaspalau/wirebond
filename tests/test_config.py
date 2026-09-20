"""Tests for WireBond analysis configuration."""

import pytest

from wirebond.config import AnalysisConfig, validate_ip


def test_valid_ipv4() -> None:
    assert validate_ip("10.10.2.2") == "10.10.2.2"


def test_valid_ipv6() -> None:
    assert validate_ip("2001:db8::1") == "2001:db8::1"


@pytest.mark.parametrize(
    "value",
    [
        "999.10.2.2",
        "10.10.1",
        "hello",
        "",
    ],
)
def test_invalid_ip(value: str) -> None:
    with pytest.raises(ValueError):
        validate_ip(value)


def test_global_analysis_config() -> None:
    config = AnalysisConfig()

    assert config.target_ip is None
    assert config.scope == "global"
    assert config.display_filter is None


def test_ipv4_analysis_config() -> None:
    config = AnalysisConfig(target_ip="10.10.2.2")

    assert config.scope == "host"
    assert config.target_ip == "10.10.2.2"
    assert config.display_filter == "ip.addr == 10.10.2.2"


def test_ipv6_analysis_config() -> None:
    config = AnalysisConfig(target_ip="2001:db8::1")

    assert config.scope == "host"
    assert config.display_filter == "ipv6.addr == 2001:db8::1"
