"""Simplified TSA Level 0 network reception checks."""

from models.signal_message import SignalMessage
from models.terminal import Terminal


def matches_network(terminal: Terminal, signal_message: SignalMessage) -> bool:
    """Return whether both NPG and NET match the receiving terminal.

    This models network-address matching only. It does not simulate radio
    propagation, collisions, synchronization, or successful bit reception.
    SISO-STD-002-2021 Section 4.1.2.1 permits this simplified comparison.
    """

    if not isinstance(terminal, Terminal):
        raise ValueError("Receiver must be a Terminal.")
    if not isinstance(signal_message, SignalMessage):
        raise ValueError("Input must be a SignalMessage.")

    header = signal_message.header
    return (
        terminal.npg_number == header.npg_number
        and terminal.net_number == header.net_number
    )
