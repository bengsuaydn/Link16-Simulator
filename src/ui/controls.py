from pathlib import Path

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QPushButton, QWidget

from src.scenario.scenario import Scenario
from src.scenario.simulation import Simulation

SPEEDS = [1, 5, 20, 60]
PRESET_FOLDER = "scenarios/preset"


class Controls(QWidget):
    def __init__(self, simulation: Simulation) -> None:
        super().__init__()
        self.simulation = simulation

        self.scenario_box = QComboBox()
        for path in sorted(Path(PRESET_FOLDER).glob("*.json")):
            self.scenario_box.addItem(Scenario.load(str(path)).name, str(path))
        self.scenario_box.setCurrentIndex(
            self.scenario_box.findData(simulation.scenario_path))

        start_button = QPushButton("Başlat")
        pause_button = QPushButton("Duraklat")
        self.reset_button = QPushButton("Sıfırla")
        speed_box = QComboBox()
        speed_box.addItems([f"{speed}x" for speed in SPEEDS])
        self.time_label = QLabel()

        start_button.clicked.connect(simulation.start)
        pause_button.clicked.connect(simulation.pause)
        self.reset_button.clicked.connect(simulation.reset)
        speed_box.currentIndexChanged.connect(self._change_speed)
        self.scenario_box.currentIndexChanged.connect(self._change_scenario)

        layout = QHBoxLayout(self)
        for widget in (self.scenario_box, start_button, pause_button,
                       self.reset_button, speed_box):
            layout.addWidget(widget)
        layout.addStretch()
        layout.addWidget(self.time_label)
        self.show_time()

    def show_time(self) -> None:
        self.time_label.setText(f"Süre: {self.simulation.time:.0f} sn")

    def _change_speed(self, index: int) -> None:
        self.simulation.speed = SPEEDS[index]

    def _change_scenario(self) -> None:
        self.simulation.scenario_path = self.scenario_box.currentData()
        self.simulation.reset()