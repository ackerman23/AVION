"""Opt-in local UDP test harness controller for the AVION Yamcs container.

Disabled by default. Only active when ``AVION_ENABLE_TEST_HARNESS=true`` is
explicitly set in a local development or demo environment. This module is a
non-operational test feeder and is kept separate from ``avion.plugins.yamcs``,
which remains strictly read-only.
"""

from __future__ import annotations

import os
import socket
import struct
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

from avion.web.services import birds as birds_service

PACKET_STRUCT = struct.Struct(">HHHHhhhHh")
CCSDS_APID_1 = 0x0801
CCSDS_PAYLOAD_LEN_MINUS_1 = 11

GOLDEN_FRAMES: tuple[tuple[str, float, float, float, float, float, float], ...] = (
    ("nominal-1", 4.120, 180.0, 22.50, 18.40, 2150.0, 120.0),
    ("warning-high-vbat", 4.300, 210.0, 24.00, 19.10, 2200.0, 125.0),
    ("critical-high-vbat-temp", 4.410, -1600.0, 62.50, 52.00, 2300.0, 130.0),
    ("warning-low-vbat", 3.400, -450.0, -12.50, -15.00, 120.0, 5.0),
    ("nominal-recovery", 3.980, 95.0, 20.10, 16.80, 1980.0, 110.0),
)


def harness_enabled() -> bool:
    return os.getenv("AVION_ENABLE_TEST_HARNESS", "false").strip().lower() in {
        "1",
        "true",
        "yes",
    }


def _clamp_u16(value: float) -> int:
    return max(0, min(65535, int(round(value))))


def _clamp_i16(value: float) -> int:
    return max(-32768, min(32767, int(round(value))))


def _encode_packet(
    seq: int,
    vbat_v: float,
    ibatt_ma: float,
    tbatt_degc: float,
    tpy_degc: float,
    vpy_mv: float,
    ipy_ma: float,
) -> bytes:
    return PACKET_STRUCT.pack(
        CCSDS_APID_1,
        0xC000 | (seq & 0x3FFF),
        CCSDS_PAYLOAD_LEN_MINUS_1,
        _clamp_u16(vbat_v * 1000.0),
        _clamp_i16(ibatt_ma),
        _clamp_i16(tbatt_degc * 100.0),
        _clamp_i16(tpy_degc * 100.0),
        _clamp_u16(vpy_mv),
        _clamp_i16(ipy_ma),
    )


def _load_birds_frames(limit: int = 100) -> list[tuple[str, float, float, float, float, float, float]]:
    import openpyxl

    path: Optional[Path] = birds_service.birds_workbook("UGUISU")
    if path is None:
        raise FileNotFoundError("UGUISU.xlsx is not populated")

    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb["23 October 2020"]
        rows = list(ws.iter_rows(values_only=True))
    finally:
        wb.close()

    if not rows:
        raise ValueError("workbook sheet is empty")
    headers = list(rows[0])
    col = {name: idx for idx, name in enumerate(headers)}
    required = ("Vbat (V)", "Ibatt(mA)", "Tbatt (\u2103)", "Tpy (\u00b0C)", "Vpy (mV)", "Ipy (mA)")
    missing = [name for name in required if name not in col]
    if missing:
        raise ValueError(f"workbook sheet missing columns: {missing}")
    frames: list[tuple[str, float, float, float, float, float, float]] = []
    for row_num, row in enumerate(rows[1 : 1 + limit], start=2):
        if any(col[name] >= len(row) or row[col[name]] is None for name in required):
            continue
        vals = [row[col[name]] for name in required]
        frames.append(
            (
                f"UGUISU row-{row_num}",
                float(vals[0]),
                float(vals[1]),
                float(vals[2]),
                float(vals[3]),
                float(vals[4]),
                float(vals[5]),
            )
        )
    if not frames:
        raise ValueError("no usable rows found in UGUISU.xlsx")
    return frames


class UdpTestHarness:
    """Thread-safe Start/Stop UDP packet feeder for local Yamcs demos."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._mode = "golden"
        self._interval = 1.0
        self._packets_sent = 0
        self._started_at: Optional[str] = None
        self._last_packet_at: Optional[str] = None
        self._stopped_at: Optional[str] = None
        self._last_frame: Optional[str] = None
        self._error: Optional[str] = None

    def _target(self) -> tuple[str, int]:
        host = os.getenv("AVION_YAMCS_TM_HOST", "localhost").strip() or "localhost"
        try:
            port = int(os.getenv("AVION_YAMCS_TM_PORT", "10015"))
        except ValueError:
            port = 10015
        if not (1 <= port <= 65535):
            port = 10015
        return host, port

    def status(self) -> dict[str, Any]:
        host, port = self._target()
        with self._lock:
            running = self._thread is not None and self._thread.is_alive()
            return {
                "enabled": harness_enabled(),
                "running": running,
                "mode": self._mode,
                "interval": self._interval,
                "target": f"{host}:{port}",
                "packets_sent": self._packets_sent,
                "started_at": self._started_at,
                "last_packet_at": self._last_packet_at,
                "stopped_at": self._stopped_at,
                "last_frame": self._last_frame,
                "error": self._error,
            }

    def start(self, *, mode: str = "golden", interval: float = 1.0) -> dict[str, Any]:
        if not harness_enabled():
            raise PermissionError("UDP test harness is disabled (set AVION_ENABLE_TEST_HARNESS=true)")
        if mode not in {"golden", "birds"}:
            raise ValueError("mode must be 'golden' or 'birds'")
        interval = max(0.1, min(10.0, float(interval)))

        frames = list(GOLDEN_FRAMES) if mode == "golden" else _load_birds_frames()
        host, port = self._target()

        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return self.status()
            self._stop_event.clear()
            self._mode = mode
            self._interval = interval
            self._packets_sent = 0
            self._started_at = datetime.now(timezone.utc).isoformat()
            self._last_packet_at = None
            self._stopped_at = None
            self._last_frame = None
            self._error = None

            self._thread = threading.Thread(
                target=self._run_loop,
                args=(frames, host, port, interval),
                name="avion-yamcs-udp-harness",
                daemon=True,
            )
            self._thread.start()
        return self.status()

    def stop(self) -> dict[str, Any]:
        if not harness_enabled():
            raise PermissionError("UDP test harness is disabled (set AVION_ENABLE_TEST_HARNESS=true)")
        with self._lock:
            self._stop_event.set()
            thread = self._thread
        if thread is not None and thread.is_alive():
            thread.join(timeout=2.0)
        with self._lock:
            self._thread = None
            if self._started_at is not None:
                stopped_dt = datetime.now(timezone.utc) + timedelta(seconds=1)
                if self._last_packet_at:
                    last_dt = datetime.fromisoformat(self._last_packet_at) + timedelta(seconds=1)
                    if last_dt > stopped_dt:
                        stopped_dt = last_dt
                self._stopped_at = stopped_dt.isoformat()
        return self.status()

    def _run_loop(
        self,
        frames: list[tuple[str, float, float, float, float, float, float]],
        host: str,
        port: int,
        interval: float,
    ) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        seq = 0
        try:
            while not self._stop_event.is_set():
                label, vbat, ibatt, tbatt, tpy, vpy, ipy = frames[seq % len(frames)]
                packet = _encode_packet(seq, vbat, ibatt, tbatt, tpy, vpy, ipy)
                sock.sendto(packet, (host, port))
                now = datetime.now(timezone.utc).isoformat()
                summary = (
                    f"{label}: Vbat={vbat:.3f}V, Ibatt={ibatt:.0f}mA, "
                    f"Tbatt={tbatt:.2f}°C"
                )
                with self._lock:
                    self._packets_sent += 1
                    self._last_packet_at = now
                    self._last_frame = summary
                seq += 1
                self._stop_event.wait(interval)
        except OSError as exc:
            with self._lock:
                self._error = str(exc)
        finally:
            sock.close()


harness = UdpTestHarness()
