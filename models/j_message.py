"""Abstract J-message data model used by the TSA Level 0 prototype."""

from dataclasses import dataclass

from .terminal import Terminal


@dataclass(frozen=True)
class JMessage:
    """A J message represented by its sender and abstract J-word count."""

    sender: Terminal
    j_word_count: int

    def __post_init__(self) -> None:
        if not isinstance(self.sender, Terminal):
            raise ValueError("J message sender must be a Terminal.")
        if isinstance(self.j_word_count, bool) or not isinstance(self.j_word_count, int):
            raise ValueError("J-word count must be an integer.")
        if self.j_word_count <= 0:
            raise ValueError("J-word count must be greater than zero.")
