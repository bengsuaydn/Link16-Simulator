from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QWidget

from src.scenario.simulation import Simulation
from src.scenario.target import TargetIdentity

MAP_SIZE_KM = 400

TARGET_COLORS = {
    TargetIdentity.FRIEND: QColor("green"),
    TargetIdentity.HOSTILE: QColor("red"),
    TargetIdentity.UNKNOWN: QColor("orange"),
}


class MapView(QWidget):
    def __init__(self, simulation: Simulation) -> None:
        super().__init__()
        self.simulation = simulation
        self.setMinimumSize(500, 500)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("white"))
        painter.setPen(Qt.PenStyle.NoPen)

        for terminal in self.simulation.scenario.terminals:
            point = self._to_screen(terminal.position)
            painter.setBrush(QColor("blue"))
            painter.drawRect(int(point.x()) - 6, int(point.y()) - 6, 12, 12)
            self._label(painter, point, terminal.name)

        for target in self.simulation.scenario.targets:
            point = self._to_screen(target.position)
            painter.setBrush(TARGET_COLORS[target.identity])
            painter.drawEllipse(point, 6, 6)
            self._label(painter, point, target.name)

    def _label(self, painter: QPainter, point: QPointF, text: str) -> None:
        painter.setPen(QColor("black"))
        painter.drawText(point + QPointF(10, 4), text)
        painter.setPen(Qt.PenStyle.NoPen)

    def _to_screen(self, position: tuple[float, float]) -> QPointF:
        """km koordinatını ekran pikseline çevirir (y yukarı doğru artar)."""
        scale = min(self.width(), self.height()) / MAP_SIZE_KM
        x, y = position
        return QPointF(x * scale, self.height() - y * scale)