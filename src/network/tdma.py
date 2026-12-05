from src.scenario.terminal import Terminal

SLOT_DURATION = 1 / 128   # saniye (7,8125 ms)
SLOTS_PER_FRAME = 1536    # 12 saniyelik çerçeve


class TdmaScheduler:
    def __init__(self) -> None:
        self.slot_duration = SLOT_DURATION
        self.slots: dict[int, Terminal] = {}

    def assign_slots(self, terminals: list[Terminal]) -> None:
        """Her terminale çerçevede eşit aralıklı bir dilim verir."""
        self.slots = {}
        if not terminals:
            return
        gap = SLOTS_PER_FRAME // len(terminals)
        for index, terminal in enumerate(terminals):
            self.slots[index * gap] = terminal

    def current_sender(self, slot: int) -> Terminal | None:
        return self.slots.get(slot % SLOTS_PER_FRAME)