"""Example message 'EngineStatus' (ID 0x100). This signal layout is an invented teaching example,
not a real J1939 or DBC definition.

Byte layout (8 bytes):
  0-1  rpm raw, unsigned 16-bit big-endian, rpm = raw * 0.25            valid 0 .. 8000 rpm
  2    coolant raw, unsigned 8-bit, temp_C = raw - 40                    valid -40 .. 215 C
  3    throttle raw, unsigned 8-bit, percent = raw * 0.4                 valid 0 .. 100 %
  4    flag bits: bit0 engine_running, bit1 check_engine, bit2 overheat
  5    rolling counter 0..255 (wraps), lets the receiver detect lost frames
  6    reserved, always 0
  7    checksum = XOR of bytes 0..6
"""
from dataclasses import dataclass

from cantest.frame import CANFrame

ENGINE_STATUS_ID = 0x100
RPM_SCALE = 0.25
THROTTLE_SCALE = 0.4
RPM_MAX = 8000.0
COOLANT_MIN, COOLANT_MAX = -40, 215
FLAG_ENGINE_RUNNING, FLAG_CHECK_ENGINE, FLAG_OVERHEAT = 0x01, 0x02, 0x04
_ALL_FLAGS = FLAG_ENGINE_RUNNING | FLAG_CHECK_ENGINE | FLAG_OVERHEAT


class ChecksumError(ValueError):
    """The received frame's checksum does not match its payload."""


@dataclass(frozen=True)
class EngineStatus:
    rpm: float
    coolant_c: int
    throttle_pct: float
    flags: int = 0
    counter: int = 0


def _checksum(payload7: bytes) -> int:
    value = 0
    for b in payload7:
        value ^= b
    return value


def encode(status: EngineStatus) -> CANFrame:
    if not 0 <= status.rpm <= RPM_MAX:
        raise ValueError(f"rpm must be 0..{RPM_MAX}, got {status.rpm}")
    if not COOLANT_MIN <= status.coolant_c <= COOLANT_MAX:
        raise ValueError(f"coolant must be {COOLANT_MIN}..{COOLANT_MAX} C, got {status.coolant_c}")
    if not 0 <= status.throttle_pct <= 100:
        raise ValueError(f"throttle must be 0..100 %, got {status.throttle_pct}")
    if status.flags & ~_ALL_FLAGS:
        raise ValueError(f"unknown flag bits in {status.flags:#x}")
    if not 0 <= status.counter <= 255:
        raise ValueError("counter must be 0..255")
    raw_rpm = round(status.rpm / RPM_SCALE)
    payload = bytes([raw_rpm >> 8, raw_rpm & 0xFF, status.coolant_c - COOLANT_MIN,
                     round(status.throttle_pct / THROTTLE_SCALE), status.flags, status.counter, 0])
    return CANFrame(ENGINE_STATUS_ID, payload + bytes([_checksum(payload)]))


def decode(frame: CANFrame) -> EngineStatus:
    if frame.arbitration_id != ENGINE_STATUS_ID or frame.is_extended:
        raise ValueError(f"not an EngineStatus frame: {frame}")
    if frame.dlc != 8:
        raise ValueError(f"EngineStatus needs 8 data bytes, got {frame.dlc}")
    if _checksum(frame.data[:7]) != frame.data[7]:
        raise ChecksumError(f"checksum mismatch in {frame}")
    raw_rpm = (frame.data[0] << 8) | frame.data[1]
    return EngineStatus(rpm=raw_rpm * RPM_SCALE, coolant_c=frame.data[2] + COOLANT_MIN,
                        throttle_pct=frame.data[3] * THROTTLE_SCALE, flags=frame.data[4], counter=frame.data[5])
