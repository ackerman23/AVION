"""Test-harness UDP packet sender for the local AVION Yamcs instance.

This script lives outside ``src/avion`` so AVION itself remains strictly
read-only. It encodes EPS telemetry into the 18-byte CCSDS packet defined in
``yamcs/mdb/avion-eps.xml`` and sends it to Yamcs's ``tm_realtime`` UDP link.

Modes:
  golden  Send 5 known-answer packets (nominal, warning high, critical high,
          warning low, recovery) for deterministic alarm & mapping checks.
  birds   Read real on-orbit rows from a BIRDS EPS workbook (e.g. UGUISU.xlsx)
          and stream their battery and +Y panel channels into Yamcs.
"""

from __future__ import annotations

import argparse
import socket
import struct
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable

# >HHHHhhhHh:
#   CCSDS_Version (u16), CCSDS_Seq (u16), CCSDS_Length (u16),
#   BatteryVoltage (u16, 1e-3 V), BatteryCurrent (i16, mA),
#   BatteryTemperature (i16, 1e-2 degC), PanelPyTemperature (i16, 1e-2 degC),
#   PanelPyVoltage (u16, mV), PanelPyCurrent (i16, mA)
PACKET_STRUCT = struct.Struct(">HHHHhhhHh")
CCSDS_APID_1 = 0x0801
CCSDS_PAYLOAD_LEN_MINUS_1 = 11  # 12 bytes of EPS payload - 1

# Golden test sequence: (label, vbat_V, ibatt_mA, tbatt_degC, tpy_degC, vpy_mV, ipy_mA)
GOLDEN_FRAMES: tuple[tuple[str, float, float, float, float, float, float], ...] = (
    ("nominal-1", 4.120, 180.0, 22.50, 18.40, 2150.0, 120.0),
    ("warning-high-vbat", 4.300, 210.0, 24.00, 19.10, 2200.0, 125.0),
    ("critical-high-vbat-temp", 4.410, -1600.0, 62.50, 52.00, 2300.0, 130.0),
    ("warning-low-vbat", 3.400, -450.0, -12.50, -15.00, 120.0, 5.0),
    ("nominal-recovery", 3.980, 95.0, 20.10, 16.80, 1980.0, 110.0),
)


def _clamp_u16(value: float) -> int:
    return max(0, min(65535, int(round(value))))


def _clamp_i16(value: float) -> int:
    return max(-32768, min(32767, int(round(value))))


def encode_eps_packet(
    seq: int,
    *,
    vbat_v: float,
    ibatt_ma: float,
    tbatt_degc: float,
    tpy_degc: float,
    vpy_mv: float,
    ipy_ma: float,
) -> bytes:
    ccsds_seq = 0xC000 | (seq & 0x3FFF)
    return PACKET_STRUCT.pack(
        CCSDS_APID_1,
        ccsds_seq,
        CCSDS_PAYLOAD_LEN_MINUS_1,
        _clamp_u16(vbat_v * 1000.0),
        _clamp_i16(ibatt_ma),
        _clamp_i16(tbatt_degc * 100.0),
        _clamp_i16(tpy_degc * 100.0),
        _clamp_u16(vpy_mv),
        _clamp_i16(ipy_ma),
    )


def _iter_birds_frames(
    workbook_path: Path,
    *,
    sheet: str,
    first_row: int,
    last_row: int,
) -> Iterable[tuple[str, float, float, float, float, float, float]]:
    import openpyxl

    if not workbook_path.is_file():
        raise FileNotFoundError(f"workbook not found: {workbook_path}")

    wb = openpyxl.load_workbook(workbook_path, read_only=True, data_only=True)
    try:
        ws = wb[sheet]
        rows = list(ws.iter_rows(values_only=True))
    finally:
        wb.close()

    headers = list(rows[0])
    col = {name: idx for idx, name in enumerate(headers)}
    required = ("Vbat (V)", "Ibatt(mA)", "Tbatt (\u2103)", "Tpy (\u00b0C)", "Vpy (mV)", "Ipy (mA)")
    missing = [name for name in required if name not in col]
    if missing:
        raise ValueError(f"workbook sheet '{sheet}' missing columns: {missing}")

    for row_num in range(first_row, min(last_row, len(rows)) + 1):
        row = rows[row_num - 1]
        vals = [row[col[name]] for name in required]
        if any(v is None for v in vals):
            continue
        yield (
            f"row-{row_num}",
            float(vals[0]),
            float(vals[1]),
            float(vals[2]),
            float(vals[3]),
            float(vals[4]),
            float(vals[5]),
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Send AVION EPS telemetry packets to Yamcs over UDP."
    )
    parser.add_argument("--mode", choices=("golden", "birds"), default="golden")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=10015)
    parser.add_argument("--interval", type=float, default=0.25, help="seconds between packets")
    parser.add_argument(
        "--workbook",
        default="data/raw/birds/67ad4435c5329abde65afc16e30d725cd5f2653c/UGUISU.xlsx",
    )
    parser.add_argument("--sheet", default="23 October 2020")
    parser.add_argument("--first-row", type=int, default=2)
    parser.add_argument("--last-row", type=int, default=21)
    args = parser.parse_args()

    if args.mode == "golden":
        frames = list(GOLDEN_FRAMES)
    else:
        frames = list(
            _iter_birds_frames(
                Path(args.workbook),
                sheet=args.sheet,
                first_row=args.first_row,
                last_row=args.last_row,
            )
        )

    if not frames:
        raise SystemExit("no frames to send")

    start_utc = datetime.now(timezone.utc)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        for seq, (label, vbat, ibatt, tbatt, tpy, vpy, ipy) in enumerate(frames):
            packet = encode_eps_packet(
                seq,
                vbat_v=vbat,
                ibatt_ma=ibatt,
                tbatt_degc=tbatt,
                tpy_degc=tpy,
                vpy_mv=vpy,
                ipy_ma=ipy,
            )
            sock.sendto(packet, (args.host, args.port))
            print(
                f"sent seq={seq:02d} [{label}] Vbat={vbat:.3f}V Ibatt={ibatt:.0f}mA "
                f"Tbatt={tbatt:.2f}C Tpy={tpy:.2f}C Vpy={vpy:.0f}mV Ipy={ipy:.0f}mA"
            )
            time.sleep(args.interval)
    finally:
        sock.close()

    stop_utc = datetime.now(timezone.utc) + timedelta(seconds=1)
    print()
    print(f"Sent {len(frames)} packets to {args.host}:{args.port} (mode={args.mode})")
    print(f"Window UTC: --start {start_utc.isoformat()} --stop {stop_utc.isoformat()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
