from PySide6.QtWidgets import QHeaderView, QTableWidget, QTableWidgetItem

from src.analysis.message_log import MessageLog
from src.network.messages import Message

COLUMNS = ["Süre", "Gönderen", "Mesaj", "NPG", "Alanlar", "İçerik"]


class MessageTable(QTableWidget):
    def __init__(self, log: MessageLog) -> None:
        super().__init__(0, len(COLUMNS))
        self.log = log
        self.setHorizontalHeaderLabels(COLUMNS)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.horizontalHeader().setStretchLastSection(True)

    def refresh(self) -> None:
        """Kayda yeni eklenen mesajları tabloya yazar."""
        new_messages = self.log.messages[self.rowCount():]
        for message in new_messages:
            self._add_row(message)
        if new_messages:
            self.scrollToBottom()

    def clear_rows(self) -> None:
        self.setRowCount(0)

    def _add_row(self, message: Message) -> None:
        if message.track is not None:
            content = f"İz: {message.track.target_name}"
        else:
            content = "Konum"
        receivers = ", ".join(t.name for t in message.receivers) or "-"
        values = [f"{message.time:.1f}", message.sender.name, message.type.value,
                  str(message.npg.number), receivers, content]

        row = self.rowCount()
        self.insertRow(row)
        for column, value in enumerate(values):
            self.setItem(row, column, QTableWidgetItem(value))