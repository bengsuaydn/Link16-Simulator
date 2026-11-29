"""Minimal orchestration for the TSA Level 0 prototype."""

from dataclasses import dataclass
from typing import Iterable

from models.j_message import JMessage
from models.signal_message import SignalMessage
from models.terminal import Terminal
from models.transmitter_parameters import TransmitterParameters
from network.reception import matches_network


@dataclass(frozen=True)
class MessageReceptionResult:
    """Transmitter data, one Signal Message, and terminals with matching NPG/NET."""

    transmitter_parameters: TransmitterParameters
    signal_message: SignalMessage
    matching_terminals: tuple[Terminal, ...]


def run_level0_simulation(
    terminals: Iterable[Terminal],
    messages: Iterable[JMessage],
) -> tuple[MessageReceptionResult, ...]:
    """Build one Signal Message per J message and list network matches."""

    terminal_list = tuple(terminals)
    message_list = tuple(messages)

    if any(not isinstance(terminal, Terminal) for terminal in terminal_list):
        raise ValueError("All simulation terminals must be Terminal instances.")
    if any(not isinstance(message, JMessage) for message in message_list):
        raise ValueError("All simulation messages must be JMessage instances.")

    known_terminals = set(terminal_list)
    results = []

    for message in message_list:
        if message.sender not in known_terminals:
            raise ValueError(
                f"Message sender '{message.sender.name}' is not in the simulation terminals."
            )

        signal_message = SignalMessage(message)
        transmitter_parameters = TransmitterParameters(message.sender)
        matching_terminals = tuple(
            terminal
            for terminal in terminal_list
            if matches_network(terminal, signal_message)
        )
        results.append(
            MessageReceptionResult(
                transmitter_parameters=transmitter_parameters,
                signal_message=signal_message,
                matching_terminals=matching_terminals,
            )
        )

    return tuple(results)
