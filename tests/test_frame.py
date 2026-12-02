import pytest

from cantest.frame import CANFrame


def test_valid_standard_frame():
    f = CANFrame(0x7FF, bytes(8))
    assert f.dlc == 8 and not f.is_extended


def test_standard_id_too_large_rejected():
    with pytest.raises(ValueError):
        CANFrame(0x800, b"")


def test_extended_id_accepts_29_bits():
    assert CANFrame(0x1FFFFFFF, b"\x01", is_extended=True).arbitration_id == 0x1FFFFFFF


def test_extended_id_too_large_rejected():
    with pytest.raises(ValueError):
        CANFrame(0x20000000, b"", is_extended=True)


def test_negative_id_rejected():
    with pytest.raises(ValueError):
        CANFrame(-1, b"")


def test_more_than_eight_bytes_rejected():
    with pytest.raises(ValueError):
        CANFrame(0x100, bytes(9))


def test_non_bytes_payload_rejected():
    with pytest.raises(TypeError):
        CANFrame(0x100, "abc")


def test_zero_length_frame_allowed():
    assert CANFrame(0x100, b"").dlc == 0
