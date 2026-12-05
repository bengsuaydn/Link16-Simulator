from dataclasses import dataclass, field
from enum import Enum
from src.scenario.movement import move_along_route


class TargetIdentity(Enum):
    FRIEND = "friend"
    HOSTILE = "hostile"
    UNKNOWN = "unknown"


class TargetType(Enum):
    AIR = "air"
    SURFACE = "surface"
    LAND = "land"


# km/sa
TARGET_SPEEDS = {
    TargetType.AIR: 700.0,
    TargetType.SURFACE: 40.0,
    TargetType.LAND: 30.0,
}


@dataclass
class Target:
    name: str
    identity: TargetIdentity
    type: TargetType
    position: tuple[float, float]  # (x, y), km
    route: list[tuple[float, float]] = field(default_factory=list)
    speed: float = field(init=False)  # km/sa

    def __post_init__(self) -> None:
        self.speed = TARGET_SPEEDS[self.type]

    def move(self, seconds: float) -> None:
        self.position = move_along_route(self.position, self.route, self.speed, seconds)