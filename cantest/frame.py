"""A classic CAN data frame with validation (no hardware needed)."""
from dataclasses import dataclass

STD_MAX_ID = 0x7FF         # 11-bit standard identifier
EXT_MAX_ID = 0x1FFFFFFF    # 29-bit extended identifier
MAX_DLC = 8                # classic CAN carries at most 8 data bytes


@dataclass(frozen=True)
class CANFrame:
    arbitration_id: int
    data: bytes
    is_extended: bool = False

    def __post_init__(self):
        if not isinstance(self.data, (bytes, bytearray)):
            raise TypeError("data must be bytes")
        object.__setattr__(self, "data", bytes(self.data))
        if len(self.data) > MAX_DLC:
            raise ValueError(f"classic CAN allows at most {MAX_DLC} data bytes, got {len(self.data)}")
        limit = EXT_MAX_ID if self.is_extended else STD_MAX_ID
        if not isinstance(self.arbitration_id, int) or not 0 <= self.arbitration_id <= limit:
            raise ValueError(f"arbitration id must be 0..{hex(limit)} for this frame type")

    @property
    def dlc(self) -> int:
        return len(self.data)

    def __str__(self) -> str:
        return f"ID=0x{self.arbitration_id:X} DLC={self.dlc} DATA={self.data.hex(' ').upper()}"
