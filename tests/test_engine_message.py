import pytest

from cantest.engine_message import (ChecksumError, ENGINE_STATUS_ID, FLAG_CHECK_ENGINE, FLAG_ENGINE_RUNNING,
                                    EngineStatus, decode, encode)
from cantest.frame import CANFrame


@pytest.mark.parametrize("status", [
    EngineStatus(0, -40, 0, 0, 0),                              # lower boundaries
    EngineStatus(8000, 215, 100, FLAG_ENGINE_RUNNING, 255),     # upper boundaries
    EngineStatus(1500.25, 90, 40.0, FLAG_ENGINE_RUNNING, 7),
    EngineStatus(3000, 105, 60.0, FLAG_ENGINE_RUNNING | FLAG_CHECK_ENGINE, 100),
])
def test_encode_decode_round_trip(status):
    out = decode(encode(status))
    assert out.rpm == pytest.approx(status.rpm)
    assert out.coolant_c == status.coolant_c
    assert out.throttle_pct == pytest.approx(status.throttle_pct)
    assert out.flags == status.flags and out.counter == status.counter


def test_known_byte_layout():
    f = encode(EngineStatus(rpm=1000, coolant_c=80, throttle_pct=40, flags=1, counter=9))
    assert f.arbitration_id == ENGINE_STATUS_ID
    assert f.data[:2] == (4000).to_bytes(2, "big")       # 1000 rpm / 0.25
    assert f.data[2] == 120 and f.data[3] == 100         # 80 + 40, 40 % / 0.4
    assert f.data[7] == f.data[0] ^ f.data[1] ^ f.data[2] ^ f.data[3] ^ f.data[4] ^ f.data[5] ^ f.data[6]


@pytest.mark.parametrize("bad", [
    EngineStatus(-1, 80, 10),
    EngineStatus(8000.5, 80, 10),
    EngineStatus(1000, -41, 10),
    EngineStatus(1000, 216, 10),
    EngineStatus(1000, 80, -0.1),
    EngineStatus(1000, 80, 100.1),
    EngineStatus(1000, 80, 10, flags=0x08),
    EngineStatus(1000, 80, 10, counter=256),
])
def test_encode_rejects_out_of_range_values(bad):
    with pytest.raises(ValueError):
        encode(bad)


def test_decode_rejects_wrong_id():
    f = encode(EngineStatus(1000, 80, 10))
    with pytest.raises(ValueError):
        decode(CANFrame(0x101, f.data))


def test_decode_rejects_extended_frame_with_same_id():
    f = encode(EngineStatus(1000, 80, 10))
    with pytest.raises(ValueError):
        decode(CANFrame(ENGINE_STATUS_ID, f.data, is_extended=True))


def test_decode_rejects_short_frame():
    with pytest.raises(ValueError):
        decode(CANFrame(ENGINE_STATUS_ID, bytes(7)))


def test_decode_detects_corrupted_payload():
    f = encode(EngineStatus(1000, 80, 10))
    bad = CANFrame(f.arbitration_id, bytes([f.data[0] ^ 0x01]) + f.data[1:])
    with pytest.raises(ChecksumError):
        decode(bad)
