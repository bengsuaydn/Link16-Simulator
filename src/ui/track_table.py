from PySide6.QtWidgets import (QComboBox, QHeaderView, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from src.scenario.simulation import Simulation

COLUMNS = ["Hedef", "Kimlik", "Tip", "Konum (km)", "Yaş (sn)"]
IDENTITY_NAMES = {"friend": "Dost", "hostile": "Düşman", "unknown": "Bilinmeyen"}
TYPE_NAMES = {"air": "Hava", "surface": "Su üstü", "land": "Kara"}


class TrackTable(QWidget):
    """Seçilen terminalin bildiği izleri gösterir."""

    def __init__(self, simulation: Simulation) -> None:
        super().__init__()
        self.simulation = simulation
        self.terminal_box = QComboBox()
        self.table = QTableWidget(0, len(COLUMNS))
        self.table.setHorizontalHeaderLabels(COLUMNS)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        layout = QVBoxLayout(self)
        layout.addWidget(self.terminal_box)
        layout.addWidget(self.table)
        self.refresh()

    def refresh(self) -> None:
        terminals = self.simulation.scenario.terminals
        names = [t.name for t in terminals]
        # senaryo değiştiyse terminal listesini yenile
        if names != [self.terminal_box.itemText(i) for i in range(self.terminal_box.count())]:
            self.terminal_box.clear()
            self.terminal_box.addItems(names)

        index = self.terminal_box.currentIndex()
        tracks = list(terminals[index].tracks.values()) if index >= 0 else []
        self.table.setRowCount(len(tracks))
        for row, track in enumerate(tracks):
            x, y = track.position
            values = [track.target_name,
                      IDENTITY_NAMES[track.identity.value],
                      TYPE_NAMES[track.type.value],
                      f"{x:.0f}, {y:.0f}",
                      f"{self.simulation.time - track.last_update:.0f}"]
            for column, value in enumerate(values):
                self.table.setItem(row, column, QTableWidgetItem(value))