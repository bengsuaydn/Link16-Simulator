from dataclasses import dataclass
from typing import Any


@dataclass
class Message:
    label: str
    sender: str
    npg: int
    net: int
    slot: int
    payload: dict[str, Any] | None = None
    # Number of consecutive TDMA slots reserved by this message.
    duration_slots: int = 1

    def __post_init__(self):
        if self.payload is None:
            self.payload = {}
