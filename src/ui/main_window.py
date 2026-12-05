from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMainWindow, QTabWidget, QVBoxLayout, QWidget

from src.scenario.simulation import Simulation
from src.ui.controls import Controls
from src.ui.map_view import MapView
from src.ui.message_table import MessageTable
from src.ui.timeline import Timeline
from src.ui.track_table import TrackTable

TICK_MS = 100


class MainWindow(QMainWindow):
    def __init__(self, simulation: Simulation) -> None:
        super().__init__()
        self.setWindowTitle("Link 16 Simulator")
        self.simulation = simulation
        self.controls = Controls(simulation)
        self.map_view = MapView(simulation)
        self.message_table = MessageTable(simulation.log)
        self.timeline = Timeline(simulation)
        self.track_table = TrackTable(simulation)
        tabs = QTabWidget()
        tabs.addTab(self.message_table, "Mesaj kaydı")
        tabs.addTab(self.track_table, "İz tablosu")
        self.controls.reset_button.clicked.connect(self.message_table.clear_rows)
        self.controls.scenario_box.currentIndexChanged.connect(self.message_table.clear_rows)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(self.controls)
        layout.addWidget(self.map_view, stretch=1)
        layout.addWidget(self.timeline)
        layout.addWidget(tabs)
        self.setCentralWidget(central)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(TICK_MS)

    def _tick(self) -> None:
        self.simulation.step(TICK_MS / 1000)
        self.controls.show_time()
        self.map_view.update()
        self.timeline.update()
        self.message_table.refresh()
        self.track_table.refresh()