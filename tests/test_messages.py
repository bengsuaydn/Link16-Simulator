from src.network.messages import PPLI_TYPES, TRACK_TYPES, MessageType
from src.scenario.target import TargetType
from src.scenario.terminal import TerminalType


def test_ship_uses_j2_3():
    assert PPLI_TYPES[TerminalType.SHIP] == MessageType.J2_3


def test_surface_target_uses_j3_3():
    assert TRACK_TYPES[TargetType.SURFACE] == MessageType.J3_3