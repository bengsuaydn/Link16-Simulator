from dataclasses import dataclass


@dataclass
class SlotAssignment:
    """Transmit slot block assigned to a unit on a NET and NPG."""

    net: int
    npg: int
    start_slot: int
    duration_slots: int = 1
