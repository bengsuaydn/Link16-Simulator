"""TSA Level 0 Signal Message and its Link 16 header values."""

from dataclasses import dataclass, field

from .j_message import JMessage


@dataclass(frozen=True)
class SignalMessageHeader:
    """Link 16 Simulation Network Header values for a TSA Level 0 message.

    The values follow SISO-STD-002-2021 Section 4.1.2.1. This is an in-memory
    representation; it does not serialize a DIS Signal PDU.
    """

    npg_number: int
    net_number: int
    message_type_identifier: int = field(default=0, init=False)
    siso_std_002_version: int = field(default=1, init=False)
    link16_version: int = field(default=0, init=False)
    tsec_cvll: int = field(default=255, init=False)
    msec_cvll: int = field(default=255, init=False)
    time_slot_id: int = field(default=0xFFFFFFFF, init=False)
    perceived_transmit_time: int = field(default=0xFFFFFFFFFFFFFFFF, init=False)


@dataclass(frozen=True)
class SignalMessage:
    """A Signal Message containing exactly one abstract J message."""

    j_message: JMessage
    header: SignalMessageHeader = field(init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.j_message, JMessage):
            raise ValueError("Signal Message content must be a JMessage.")

        sender = self.j_message.sender
        object.__setattr__(
            self,
            "header",
            SignalMessageHeader(
                npg_number=sender.npg_number,
                net_number=sender.net_number,
            ),
        )
