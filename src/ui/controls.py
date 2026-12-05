from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QPushButton, QWidget

from src.scenario.simulation import Simulation

SPEEDS = [1, 5, 20, 60]


class Controls(QWidget):
    def __init__(self, simulation: Simulation) -> None:
        super().__init__()
        self.simulation = simulation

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

        layout = QHBoxLayout(self)
        for widget in (start_button, pause_button, self.reset_button, speed_box):
            layout.addWidget(widget)
        layout.addStretch()
        layout.addWidget(self.time_label)
        self.show_time()

    def show_time(self) -> None:
        self.time_label.setText(f"Süre: {self.simulation.time:.0f} sn")

    def _change_speed(self, index: int) -> None:
        self.simulation.speed = SPEEDS[index]