from dataclasses import dataclass, field
from enum import Enum


class TargetIdentity(Enum):
    FRIEND = "friend"
    HOSTILE = "hostile"
    UNKNOWN = "unknown"


class TargetType(Enum):
    AIR = "air"
    SURFACE = "surface"
    LAND = "land"


@dataclass
class Target:
    name: str
    identity: TargetIdentity
    type: TargetType
    position: tuple[float, float]  # (x, y), km
    route: list[tuple[float, float]] = field(default_factory=list)
    speed: float = 0.0             # değeri sonra belirlenecek

    def move(self, seconds: float) -> None:
        pass  # sonra yazılacak