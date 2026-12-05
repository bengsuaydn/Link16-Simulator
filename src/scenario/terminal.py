from dataclasses import dataclass, field
from enum import Enum
from src.scenario.movement import move_along_route


class TerminalType(Enum):
    AIRCRAFT = "aircraft"
    SHIP = "ship"
    GROUND_STATION = "ground_station"


# tip: (hız km/sa, iletişim menzili km, algılama menzili km)
TERMINAL_VALUES = {
    TerminalType.AIRCRAFT: (800.0, 300.0, 150.0),
    TerminalType.SHIP: (50.0, 200.0, 80.0),
    TerminalType.GROUND_STATION: (0.0, 250.0, 120.0),
}


@dataclass
class Terminal:
    name: str
    type: TerminalType
    position: tuple[float, float]  # (x, y), km
    route: list[tuple[float, float]] = field(default_factory=list)
    speed: float = field(init=False)            # km/sa
    comm_range: float = field(init=False)       # km
    detection_range: float = field(init=False)  # km

    def __post_init__(self) -> None:
        self.speed, self.comm_range, self.detection_range = TERMINAL_VALUES[self.type]

    def move(self, seconds: float) -> None:
        self.position = move_along_route(self.position, self.route, self.speed, seconds)

    def detect(self, targets: list) -> list:
        return []  # sonra yazılacak