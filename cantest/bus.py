"""A simulated bus. Faults are injected by frame position, so every run is deterministic."""
from collections import deque

from cantest.frame import CANFrame


class VirtualBus:
    def __init__(self, drop_indices=(), corrupt_indices=()):
        self._queue: deque[CANFrame] = deque()
        self._sent = 0
        self.drop_indices = set(drop_indices)        # frames that are lost on the wire
        self.corrupt_indices = set(corrupt_indices)  # frames whose first data byte is flipped

    def send(self, frame: CANFrame) -> None:
        index = self._sent
        self._sent += 1
        if index in self.drop_indices:
            return
        if index in self.corrupt_indices and frame.data:
            frame = CANFrame(frame.arbitration_id, bytes([frame.data[0] ^ 0xFF]) + frame.data[1:], frame.is_extended)
        self._queue.append(frame)

    def recv(self):
        return self._queue.popleft() if self._queue else None

    def drain(self) -> list[CANFrame]:
        out = list(self._queue)
        self._queue.clear()
        return out
