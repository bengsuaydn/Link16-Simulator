"""Terminal data model for the TSA Level 0 prototype."""

from dataclasses import dataclass
from enum import IntEnum


class PrimaryMode(IntEnum):
    """SISO-STD-002-2021 JTIDS primary mode enumerations."""

    NTR = 1
    JTIDS_UNIT_PARTICIPANT = 2


class SecondaryMode(IntEnum):
    """SISO-STD-002-2021 JTIDS secondary mode enumerations."""

    NONE = 0
    NET_POSITION_REFERENCE = 1
    PRIMARY_NAVIGATION_CONTROLLER = 2
    SECONDARY_NAVIGATION_CONTROLLER = 3


@dataclass(frozen=True)
class Terminal:
    """A simulated terminal and the network identifiers it participates in."""

    name: str
    npg_number: int
    net_number: int
    primary_mode: PrimaryMode = PrimaryMode.JTIDS_UNIT_PARTICIPANT
    secondary_mode: SecondaryMode = SecondaryMode.NONE

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Terminal name must be a non-empty string.")

        self._validate_integer_range("NPG number", self.npg_number, 0, 511)
        self._validate_integer_range("NET number", self.net_number, 0, 127)

        try:
            object.__setattr__(self, "primary_mode", PrimaryMode(self.primary_mode))
        except (TypeError, ValueError) as error:
            raise ValueError("Primary mode must be a supported PrimaryMode value.") from error

        try:
            object.__setattr__(self, "secondary_mode", SecondaryMode(self.secondary_mode))
        except (TypeError, ValueError) as error:
            raise ValueError("Secondary mode must be a supported SecondaryMode value.") from error

    @staticmethod
    def _validate_integer_range(field_name: str, value: int, minimum: int, maximum: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{field_name} must be an integer.")
        if not minimum <= value <= maximum:
            raise ValueError(f"{field_name} must be between {minimum} and {maximum}.")
