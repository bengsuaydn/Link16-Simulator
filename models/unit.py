from dataclasses import dataclass
from models.slot_assignment import SlotAssignment


@dataclass
class Unit:
    name: str
    platform_type: str
    terminal_type: str
    net: int
    active: bool = True
    slot_assignments: list[SlotAssignment] | None = None
    listening_npgs: list[int] | None = None

    def __post_init__(self):
        if self.slot_assignments is None:
            self.slot_assignments = []
        if self.listening_npgs is None:
            self.listening_npgs = []
