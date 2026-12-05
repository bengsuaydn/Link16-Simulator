from src.network.messages import Message


class MessageLog:
    def __init__(self) -> None:
        self.messages: list[Message] = []

    def add(self, message: Message) -> None:
        self.messages.append(message)

    def clear(self) -> None:
        self.messages = []