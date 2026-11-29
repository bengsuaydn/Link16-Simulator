"""TSA Level 0 transmitter modulation parameters."""

from dataclasses import dataclass, field

from .terminal import PrimaryMode, SecondaryMode, Terminal


@dataclass(frozen=True)
class TransmitterParameters:
    """In-memory representation of the required TSA Level 0 fields.

    This models the relevant values from the transmitter message's Modulation
    Parameters. It does not serialize a DIS Transmitter PDU.
    """

    terminal: Terminal
    tsa_level: int = field(default=0, init=False)
    primary_mode: PrimaryMode = field(init=False)
    secondary_mode: SecondaryMode = field(init=False)
    synchronization_state: int = field(default=3, init=False)
    network_sync_id: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.terminal, Terminal):
            raise ValueError("Transmitter parameters must belong to a Terminal.")
        object.__setattr__(self, "primary_mode", self.terminal.primary_mode)
        object.__setattr__(self, "secondary_mode", self.terminal.secondary_mode)
