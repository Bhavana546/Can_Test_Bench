"""OPTIONAL: bridge to the python-can library (pip install python-can).
Not required for the tests and not run in the original test pass; try it yourself."""
import can

from cantest.frame import CANFrame


def to_python_can(frame: CANFrame) -> "can.Message":
    return can.Message(arbitration_id=frame.arbitration_id, data=frame.data, is_extended_id=frame.is_extended)


def from_python_can(msg: "can.Message") -> CANFrame:
    return CANFrame(msg.arbitration_id, bytes(msg.data), bool(msg.is_extended_id))


def virtual_bus_demo():
    from cantest.engine_message import EngineStatus, decode, encode
    with can.Bus(interface="virtual", channel="bench") as tx, can.Bus(interface="virtual", channel="bench") as rx:
        tx.send(to_python_can(encode(EngineStatus(rpm=1500, coolant_c=90, throttle_pct=20, flags=1, counter=1))))
        msg = rx.recv(timeout=1.0)
        print(decode(from_python_can(msg)))


if __name__ == "__main__":
    virtual_bus_demo()
