from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget

from src.network.tdma import SLOTS_PER_FRAME
from src.scenario.simulation import Simulation

COLORS = ["#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e", "#8c564b", "#17becf"]
BLOCK_WIDTH = 8  # gerçek dilim görünmeyecek kadar ince, büyütülerek çiziliyor


class Timeline(QWidget):
    """12 saniyelik TDMA çerçevesini ve üzerinde ilerleyen imleci çizer."""

    def __init__(self, simulation: Simulation) -> None:
        super().__init__()
        self.simulation = simulation
        self.setMinimumHeight(70)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        scheduler = self.simulation.scheduler
        current = int(self.simulation.time / scheduler.slot_duration) % SLOTS_PER_FRAME
        width = self.width() - BLOCK_WIDTH

        painter.fillRect(QRectF(0, 22, self.width(), 26), QColor("#dddddd"))

        for index, (slot, terminal) in enumerate(sorted(scheduler.slots.items())):
            x = width * slot / SLOTS_PER_FRAME
            color = QColor(COLORS[index % len(COLORS)])
            painter.fillRect(QRectF(x, 22, BLOCK_WIDTH, 26), color)
            painter.setPen(color)
            painter.drawText(int(x), 64, f"{terminal.name} (dilim {slot})")

        cursor_x = width * current / SLOTS_PER_FRAME
        painter.fillRect(QRectF(cursor_x, 18, 2, 34), QColor("red"))

        painter.setPen(self.palette().windowText().color())
        painter.drawText(QRectF(0, 0, self.width(), 18), Qt.AlignmentFlag.AlignLeft,
                         f"TDMA çerçevesi (12 sn)  |  Dilim: {current} / {SLOTS_PER_FRAME}"
                         f"  |  Sıradaki: {self._next_sender(current)}")

    def _next_sender(self, current: int) -> str:
        slots = self.simulation.scheduler.slots
        if not slots:
            return "-"
        upcoming = [slot for slot in slots if slot >= current]
        return slots[min(upcoming) if upcoming else min(slots)].name