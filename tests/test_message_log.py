from src.analysis.message_log import MessageLog
from src.network.messages import make_ppli
from src.scenario.terminal import Terminal, TerminalType


def test_add_and_clear():
    ship = Terminal("Gemi-1", TerminalType.SHIP, (0.0, 0.0))
    log = MessageLog()

    log.add(make_ppli(ship, now=0.0))
    assert len(log.messages) == 1

    log.clear()
    assert log.messages == []