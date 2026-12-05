from dataclasses import dataclass
from enum import Enum

from src.network.npg import NPG, PPLI, SURVEILLANCE
from src.scenario.target import TargetType
from src.scenario.terminal import Terminal, TerminalType
from src.scenario.track import Track


class MessageType(Enum):
    J2_2 = "J2.2"
    J2_3 = "J2.3"
    J2_5 = "J2.5"
    J3_2 = "J3.2"
    J3_3 = "J3.3"
    J3_5 = "J3.5"


class PresetText(Enum):
    ROGER = "Anlaşıldı"
    NEED_HELP = "Yardım gerekiyor"
    TARGET_SIGHTED = "Hedef görüldü"
    RETURNING_TO_BASE = "Üsse dönüyorum"


PPLI_TYPES = {
    TerminalType.AIRCRAFT: MessageType.J2_2,
    TerminalType.SHIP: MessageType.J2_3,
    TerminalType.GROUND_STATION: MessageType.J2_5,
}

TRACK_TYPES = {
    TargetType.AIR: MessageType.J3_2,
    TargetType.SURFACE: MessageType.J3_3,
    TargetType.LAND: MessageType.J3_5,
}


@dataclass
class Message:
    type: MessageType
    time: float  # saniye
    sender: Terminal
    receivers: list[Terminal]
    npg: NPG
    content: PresetText | None = None
    position: tuple[float, float] | None = None  # PPLI: gönderenin konumu
    track: Track | None = None                   # iz mesajı: görülen hedef


def make_ppli(sender: Terminal, now: float) -> Message:
    return Message(PPLI_TYPES[sender.type], now, sender, [], PPLI,
                   position=sender.position)


def make_track_message(sender: Terminal, track: Track, now: float) -> Message:
    return Message(TRACK_TYPES[track.type], now, sender, [], SURVEILLANCE,
                   track=track)