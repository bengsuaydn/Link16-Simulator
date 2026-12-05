import sys

from PySide6.QtWidgets import QApplication

from src.scenario.simulation import Simulation
from src.ui.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow(Simulation("scenarios/preset/basic.json"))
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()