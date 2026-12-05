from src.network.npg import SURVEILLANCE
from src.scenario.terminal import TerminalType


def test_ship_cannot_send_surveillance():
    assert not SURVEILLANCE.can_send(TerminalType.SHIP)


def test_ship_can_receive_surveillance():
    assert SURVEILLANCE.can_receive(TerminalType.SHIP)
