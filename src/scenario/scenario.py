from dataclasses import dataclass
import json
from pathlib import Path

from src.scenario.target import Target, TargetIdentity, TargetType
from src.scenario.terminal import Terminal, TerminalType


@dataclass
class Scenario:
    name: str
    is_preset: bool
    terminals: list[Terminal]
    targets: list[Target]

    @classmethod
    def load(cls, path: str) -> "Scenario":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        terminals = [
            Terminal(t["name"], TerminalType(t["type"]), tuple(t["position"]),
                     [tuple(p) for p in t.get("route", [])])
            for t in data["terminals"]
        ]
        targets = [
            Target(t["name"], TargetIdentity(t["identity"]), TargetType(t["type"]),
                   tuple(t["position"]), [tuple(p) for p in t.get("route", [])])
            for t in data["targets"]
        ]
        return cls(data["name"], data["is_preset"], terminals, targets)