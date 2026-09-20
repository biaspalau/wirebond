"""TShark-backed PCAP ingestion for WireBond."""

from __future__ import annotations

import csv
import shutil
import subprocess
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from wirebond.config import AnalysisConfig
from wirebond.models import PacketRecord, ProtocolLayer


class TsharkError(RuntimeError):
    """Raised when TShark cannot process a capture."""


@dataclass(frozen=True)
class CaptureValidation:
    """Result of validating a packet capture with TShark."""

    valid: bool
    empty: bool
    message: str


@dataclass(frozen=True)
class CaptureStats:
    """Basic metadata derived from an entire packet capture."""

    packet_count: int
    start_time: float | None
    end_time: float | None

    @property
    def duration_seconds(self) -> float:
        if self.start_time is None or self.end_time is None:
            return 0.0

        return max(0.0, self.end_time - self.start_time)


# (internal name, TShark field)
TSHARK_FIELDS: tuple[tuple[str, str], ...] = (
    ("frame_number", "frame.number"),
    ("timestamp", "frame.time_epoch"),
    ("frame_length", "frame.len"),
    ("frame_protocols", "frame.protocols"),
    ("eth_src", "eth.src"),
    ("eth_dst", "eth.dst"),
    ("ip_src", "ip.src"),
    ("ip_dst", "ip.dst"),
    ("ip_ttl", "ip.ttl"),
    ("ip_id", "ip.id"),
    ("ip_dscp", "ip.dsfield.dscp"),
    ("ipv6_src", "ipv6.src"),
    ("ipv6_dst", "ipv6.dst"),
    ("ipv6_hlim", "ipv6.hlim"),
    ("tcp_srcport", "tcp.srcport"),
    ("tcp_dstport", "tcp.dstport"),
    ("tcp_stream", "tcp.stream"),
    ("tcp_seq", "tcp.seq"),
    ("tcp_ack", "tcp.ack"),
    ("tcp_length", "tcp.len"),
    ("tcp_flags", "tcp.flags"),
    ("udp_srcport", "udp.srcport"),
    ("udp_dstport", "udp.dstport"),
    ("icmp_type", "icmp.type"),
    ("icmp_code", "icmp.code"),
    ("tcp_retransmission", "tcp.analysis.retransmission"),
    ("tcp_fast_retransmission", "tcp.analysis.fast_retransmission"),
    ("tcp_out_of_order", "tcp.analysis.out_of_order"),
    ("tcp_duplicate_ack", "tcp.analysis.duplicate_ack"),
    ("tcp_lost_segment", "tcp.analysis.lost_segment"),
    ("tcp_zero_window", "tcp.analysis.zero_window"),
    ("tcp_window_full", "tcp.analysis.window_full"),
)


def _parse_int(value: str) -> int | None:
    """Convert a decimal or hexadecimal TShark value into an integer."""
    if not value:
        return None

    try:
        return int(value, 0)
    except ValueError:
        try:
            return int(value)
        except ValueError:
            return None


def _parse_float(value: str) -> float | None:
    """Convert a TShark string into a float."""
    if not value:
        return None

    try:
        return float(value)
    except ValueError:
        return None


def _parse_bool(value: str) -> bool:
    """Interpret presence/value of a TShark analysis field."""
    return bool(value and value not in {"0", "false", "False"})


def _build_layers(protocols: str) -> list[ProtocolLayer]:
    """Convert frame.protocols into WireBond ProtocolLayer objects."""
    if not protocols:
        return []

    return [
        ProtocolLayer(name=name, index=index)
        for index, name in enumerate(protocols.split(":"))
        if name
    ]


class TsharkReader:
    """Read packet captures using the locally installed TShark binary."""

    def __init__(self, executable: str = "tshark") -> None:
        resolved = shutil.which(executable)

        if resolved is None:
            raise TsharkError(
                "TShark was not found. Install Wireshark/TShark and ensure "
                "'tshark' is available in PATH."
            )

        self.executable = resolved

    def validate(self, path: str | Path) -> CaptureValidation:
        """Validate that a file is a readable packet capture."""
        capture = Path(path)

        if not capture.exists():
            return CaptureValidation(
                valid=False,
                empty=False,
                message=f"Capture does not exist: {capture}",
            )

        if not capture.is_file():
            return CaptureValidation(
                valid=False,
                empty=False,
                message=f"Capture is not a regular file: {capture}",
            )

        command = [
            self.executable,
            "-r",
            str(capture),
            "-c",
            "1",
            "-T",
            "fields",
            "-e",
            "frame.number",
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            error = result.stderr.strip() or "TShark could not read capture."

            return CaptureValidation(
                valid=False,
                empty=False,
                message=error,
            )

        if not result.stdout.strip():
            return CaptureValidation(
                valid=True,
                empty=True,
                message="Capture is valid but contains no packets.",
            )

        return CaptureValidation(
            valid=True,
            empty=False,
            message="Capture is readable by TShark.",
        )

    def scan_stats(self, path: str | Path) -> CaptureStats:
        """Read whole-capture frame metadata.

        This intentionally ignores AnalysisConfig because these statistics
        describe the entire PCAP rather than the selected investigation scope.
        """
        capture = Path(path)

        command = [
            self.executable,
            "-r",
            str(capture),
            "-T",
            "fields",
            "-E",
            "separator=\t",
            "-E",
            "occurrence=f",
            "-e",
            "frame.number",
            "-e",
            "frame.time_epoch",
        ]

        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        if process.stdout is None:
            raise TsharkError("Unable to read TShark standard output.")

        packet_count = 0
        start_time: float | None = None
        end_time: float | None = None

        reader = csv.reader(process.stdout, delimiter="\t")

        for row in reader:
            if len(row) < 2:
                continue

            timestamp = _parse_float(row[1])

            if timestamp is None:
                continue

            packet_count += 1

            if start_time is None:
                start_time = timestamp

            end_time = timestamp

        stderr = process.stderr.read() if process.stderr else ""
        return_code = process.wait()

        if return_code != 0:
            raise TsharkError(stderr.strip() or "TShark statistics scan failed.")

        return CaptureStats(
            packet_count=packet_count,
            start_time=start_time,
            end_time=end_time,
        )

    def read_packets(
        self,
        path: str | Path,
        *,
        capture_id: str,
        config: AnalysisConfig | None = None,
    ) -> Iterator[PacketRecord]:
        """Yield normalized PacketRecord objects from a capture."""
        capture = Path(path)
        analysis_config = config or AnalysisConfig()

        command = [
            self.executable,
            "-r",
            str(capture),
        ]

        if analysis_config.display_filter:
            command.extend(
                [
                    "-Y",
                    analysis_config.display_filter,
                ]
            )

        command.extend(
            [
                "-T",
                "fields",
                "-E",
                "separator=\t",
                "-E",
                "occurrence=f",
                "-E",
                "quote=n",
            ]
        )

        for _, tshark_field in TSHARK_FIELDS:
            command.extend(["-e", tshark_field])

        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        if process.stdout is None:
            raise TsharkError("Unable to read TShark standard output.")

        names = [name for name, _ in TSHARK_FIELDS]
        reader = csv.reader(process.stdout, delimiter="\t")

        for row in reader:
            # TShark can omit trailing empty fields.
            if len(row) < len(names):
                row.extend([""] * (len(names) - len(row)))

            values = dict(zip(names, row, strict=False))

            packet = self._row_to_packet(
                values=values,
                capture_id=capture_id,
            )

            if packet is not None:
                yield packet

        stderr = process.stderr.read() if process.stderr else ""
        return_code = process.wait()

        if return_code != 0:
            raise TsharkError(stderr.strip() or "TShark packet extraction failed.")

    @staticmethod
    def _row_to_packet(
        *,
        values: dict[str, str],
        capture_id: str,
    ) -> PacketRecord | None:
        """Normalize one TShark row into a PacketRecord."""
        frame_number = _parse_int(values["frame_number"])
        timestamp = _parse_float(values["timestamp"])

        if frame_number is None or timestamp is None:
            return None

        ip_src = values["ip_src"] or values["ipv6_src"] or None
        ip_dst = values["ip_dst"] or values["ipv6_dst"] or None

        tcp_srcport = _parse_int(values["tcp_srcport"])
        tcp_dstport = _parse_int(values["tcp_dstport"])
        udp_srcport = _parse_int(values["udp_srcport"])
        udp_dstport = _parse_int(values["udp_dstport"])

        if tcp_srcport is not None or tcp_dstport is not None:
            protocol = "TCP"
            src_port = tcp_srcport
            dst_port = tcp_dstport
        elif udp_srcport is not None or udp_dstport is not None:
            protocol = "UDP"
            src_port = udp_srcport
            dst_port = udp_dstport
        elif values["icmp_type"]:
            protocol = "ICMP"
            src_port = None
            dst_port = None
        elif values["ipv6_src"] or values["ipv6_dst"]:
            protocol = "IPv6"
            src_port = None
            dst_port = None
        elif values["ip_src"] or values["ip_dst"]:
            protocol = "IPv4"
            src_port = None
            dst_port = None
        else:
            protocol = "OTHER"
            src_port = None
            dst_port = None

        attributes = {
            "frame_protocols": values["frame_protocols"],
            "eth_src": values["eth_src"] or None,
            "eth_dst": values["eth_dst"] or None,
            "ip_id": _parse_int(values["ip_id"]),
            "ip_dscp": _parse_int(values["ip_dscp"]),
            "icmp_type": _parse_int(values["icmp_type"]),
            "icmp_code": _parse_int(values["icmp_code"]),
            "tcp_retransmission": _parse_bool(values["tcp_retransmission"]),
            "tcp_fast_retransmission": _parse_bool(
                values["tcp_fast_retransmission"]
            ),
            "tcp_out_of_order": _parse_bool(values["tcp_out_of_order"]),
            "tcp_duplicate_ack": _parse_bool(values["tcp_duplicate_ack"]),
            "tcp_lost_segment": _parse_bool(values["tcp_lost_segment"]),
            "tcp_zero_window": _parse_bool(values["tcp_zero_window"]),
            "tcp_window_full": _parse_bool(values["tcp_window_full"]),
        }

        return PacketRecord(
            frame_number=frame_number,
            timestamp=timestamp,
            capture_id=capture_id,
            src_ip=ip_src,
            dst_ip=ip_dst,
            protocol=protocol,
            src_port=src_port,
            dst_port=dst_port,
            length=_parse_int(values["frame_length"]),
            payload_length=_parse_int(values["tcp_length"]),
            ttl=_parse_int(values["ip_ttl"]),
            hop_limit=_parse_int(values["ipv6_hlim"]),
            tcp_stream=_parse_int(values["tcp_stream"]),
            tcp_seq=_parse_int(values["tcp_seq"]),
            tcp_ack=_parse_int(values["tcp_ack"]),
            tcp_flags=values["tcp_flags"] or None,
            layers=_build_layers(values["frame_protocols"]),
            attributes=attributes,
        )
