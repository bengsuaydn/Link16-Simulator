import pytest

from src.scenario.terminal import Terminal, TerminalType


def test_terminal_keeps_position():
    terminal = Terminal("Gemi-1", TerminalType.SHIP, (20.0, 20.0))
    assert terminal.position == (20.0, 20.0)


def test_new_terminal_has_no_route():
    terminal = Terminal("Gemi-1", TerminalType.SHIP, (20.0, 20.0))
    assert terminal.route == []


def test_terminals_do_not_share_route():
    first = Terminal("Gemi-1", TerminalType.SHIP, (0.0, 0.0))
    second = Terminal("Gemi-2", TerminalType.SHIP, (5.0, 5.0))

    first.route.append((10.0, 10.0))

    assert second.route == []


def test_unknown_type_is_rejected():
    with pytest.raises(ValueError):
        TerminalType("submarine")