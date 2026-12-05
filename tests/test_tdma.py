from src.network.tdma import TdmaScheduler
from src.scenario.terminal import Terminal, TerminalType


def test_slots_are_shared_in_order():
    first = Terminal("Gemi-1", TerminalType.SHIP, (0.0, 0.0))
    second = Terminal("Gemi-2", TerminalType.SHIP, (5.0, 5.0))
    scheduler = TdmaScheduler()

    scheduler.assign_slots([first, second])

    assert scheduler.current_sender(0) is first
    assert scheduler.current_sender(768) is second
    assert scheduler.current_sender(1) is None
    assert scheduler.current_sender(1536) is first