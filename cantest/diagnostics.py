"""Diagnostic checks. Fault names and thresholds are examples, not real DTCs."""
from cantest.engine_message import FLAG_OVERHEAT, EngineStatus

COOLANT_OVERTEMP_C = 110
RPM_OVERSPEED = 6500


def diagnose(status: EngineStatus) -> list[str]:
    faults = []
    if status.coolant_c > COOLANT_OVERTEMP_C:
        faults.append("COOLANT_OVERTEMP")
    if status.rpm > RPM_OVERSPEED:
        faults.append("RPM_OVERSPEED")
    overheat_flag = bool(status.flags & FLAG_OVERHEAT)
    if overheat_flag != (status.coolant_c > COOLANT_OVERTEMP_C):
        faults.append("OVERHEAT_FLAG_MISMATCH")
    return faults


def find_counter_gaps(counters: list[int]) -> list[tuple[int, int, int]]:
    """Return (previous, current, lost_frames) wherever the rolling counter (mod 256) skips."""
    gaps = []
    for prev, cur in zip(counters, counters[1:]):
        lost = (cur - prev - 1) % 256
        if lost:
            gaps.append((prev, cur, lost))
    return gaps


def find_missing_heartbeats(timestamps_ms: list[float], period_ms: float, tolerance_ms: float = 0.0):
    """Return (earlier, later, gap) wherever two frames are further apart than period + tolerance."""
    late = []
    for a, b in zip(timestamps_ms, timestamps_ms[1:]):
        if b - a > period_ms + tolerance_ms:
            late.append((a, b, b - a))
    return late
