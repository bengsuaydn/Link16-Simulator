from dataclasses import dataclass

from src.scenario.target import TargetIdentity, TargetType

TRACK_LIFETIME = 30.0  # saniye


@dataclass
class Track:
    target_name: str
    identity: TargetIdentity
    type: TargetType
    position: tuple[float, float]  # (x, y), km
    last_update: float  # saniye

    def is_expired(self, now: float) -> bool:
        return now - self.last_update > TRACK_LIFETIME