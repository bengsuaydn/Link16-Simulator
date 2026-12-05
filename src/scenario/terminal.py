from dataclasses import dataclass, field
from enum import Enum


class TerminalType(Enum):
    AIRCRAFT = "aircraft"
    SHIP = "ship"
    GROUND_STATION = "ground_station"


@dataclass
class Terminal:
    name: str
    type: TerminalType
    position: tuple[float, float]  # (x, y), km
    route: list[tuple[float, float]] = field(default_factory=list)
    speed: float = 0.0            # değeri sonra belirlenecek
    comm_range: float = 0.0       # km, sonra belirlenecek
    detection_range: float = 0.0  # km, sonra belirlenecek

    def move(self, seconds: float) -> None:
        pass  # sonra yazılacak

    def detect(self, targets: list) -> list:
        return []  # sonra yazılacak