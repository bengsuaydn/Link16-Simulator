from dataclasses import dataclass

from src.scenario.terminal import TerminalType


@dataclass(frozen=True)
class NPG:
    number: int
    name: str
    senders: frozenset[TerminalType]
    receivers: frozenset[TerminalType]

    def can_send(self, terminal_type: TerminalType) -> bool:
        return terminal_type in self.senders

    def can_receive(self, terminal_type: TerminalType) -> bool:
        return terminal_type in self.receivers


ALL_TYPES = frozenset(TerminalType)

PPLI = NPG(5, "PPLI", senders=ALL_TYPES, receivers=ALL_TYPES)

SURVEILLANCE = NPG(
    7,
    "Surveillance",
    senders=frozenset({TerminalType.AIRCRAFT, TerminalType.GROUND_STATION}),
    receivers=ALL_TYPES,
)