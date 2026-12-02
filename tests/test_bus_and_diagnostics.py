import pytest

from cantest.bus import VirtualBus
from cantest.diagnostics import diagnose, find_counter_gaps, find_missing_heartbeats
from cantest.engine_message import (FLAG_ENGINE_RUNNING, FLAG_OVERHEAT, ChecksumError, EngineStatus, decode, encode)


def _send_n(bus, n):
    for i in range(n):
        bus.send(encode(EngineStatus(1000 + i, 80, 10, FLAG_ENGINE_RUNNING, i)))


def test_frames_arrive_in_order():
    bus = VirtualBus()
    _send_n(bus, 4)
    assert [decode(f).counter for f in bus.drain()] == [0, 1, 2, 3]


def test_recv_on_empty_bus_returns_none():
    assert VirtualBus().recv() is None


def test_dropped_frame_creates_counter_gap():
    bus = VirtualBus(drop_indices={2})
    _send_n(bus, 5)
    counters = [decode(f).counter for f in bus.drain()]
    assert counters == [0, 1, 3, 4]
    assert find_counter_gaps(counters) == [(1, 3, 1)]


def test_corrupted_frame_is_detected_not_silently_accepted():
    bus = VirtualBus(corrupt_indices={1})
    _send_n(bus, 3)
    frames = bus.drain()
    decode(frames[0])
    with pytest.raises(ChecksumError):
        decode(frames[1])
    decode(frames[2])


def test_counter_gap_handles_wraparound_without_false_alarm():
    assert find_counter_gaps([254, 255, 0, 1]) == []


def test_counter_gap_across_wraparound_is_reported():
    assert find_counter_gaps([254, 1]) == [(254, 1, 2)]


@pytest.mark.parametrize("coolant,flags,expected", [
    (90, FLAG_ENGINE_RUNNING, []),
    (111, FLAG_ENGINE_RUNNING | FLAG_OVERHEAT, ["COOLANT_OVERTEMP"]),
    (111, FLAG_ENGINE_RUNNING, ["COOLANT_OVERTEMP", "OVERHEAT_FLAG_MISMATCH"]),
    (90, FLAG_OVERHEAT, ["OVERHEAT_FLAG_MISMATCH"]),
    (110, FLAG_ENGINE_RUNNING, []),   # boundary: exactly 110 is not over-temperature
])
def test_diagnose_coolant_rules(coolant, flags, expected):
    assert diagnose(EngineStatus(2000, coolant, 20, flags)) == expected


def test_diagnose_overspeed():
    assert "RPM_OVERSPEED" in diagnose(EngineStatus(6500.25, 90, 20, FLAG_ENGINE_RUNNING))
    assert "RPM_OVERSPEED" not in diagnose(EngineStatus(6500, 90, 20, FLAG_ENGINE_RUNNING))


def test_heartbeat_timeout_detected():
    assert find_missing_heartbeats([0, 10, 20, 55, 65], period_ms=10, tolerance_ms=2) == [(20, 55, 35)]


def test_heartbeat_within_tolerance_is_fine():
    assert find_missing_heartbeats([0, 11, 22], period_ms=10, tolerance_ms=2) == []
