from src.scenario.target import Target, TargetIdentity, TargetType
from src.scenario.terminal import Terminal, TerminalType


def test_detects_only_targets_in_range():
    ship = Terminal("Gemi-1", TerminalType.SHIP, (0.0, 0.0))  # algılama 80 km
    near = Target("H-1", TargetIdentity.HOSTILE, TargetType.AIR, (50.0, 0.0))
    far = Target("H-2", TargetIdentity.HOSTILE, TargetType.AIR, (200.0, 0.0))

    ship.detect([near, far], now=0.0)

    assert list(ship.tracks) == ["H-1"]


def test_track_expires():
    ship = Terminal("Gemi-1", TerminalType.SHIP, (0.0, 0.0))
    target = Target("H-1", TargetIdentity.HOSTILE, TargetType.AIR, (50.0, 0.0))

    track = ship.detect([target], now=0.0)[0]

    assert not track.is_expired(10.0)
    assert track.is_expired(31.0)