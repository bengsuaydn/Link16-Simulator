from PySide6.QtWidgets import QMainWindow

from src.scenario.simulation import Simulation
from src.ui.map_view import MapView


class MainWindow(QMainWindow):
    def __init__(self, simulation: Simulation) -> None:
        super().__init__()
        self.setWindowTitle("Link 16 Simulator")
        self.map_view = MapView(simulation)
        self.setCentralWidget(self.map_view)