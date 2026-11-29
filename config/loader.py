"""Load TSA Level 0 terminals and J messages from a JSON configuration."""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from models.j_message import JMessage
from models.terminal import PrimaryMode, SecondaryMode, Terminal


@dataclass(frozen=True)
class Level0Configuration:
    """Parsed inputs for one TSA Level 0 simulation run."""

    terminals: tuple[Terminal, ...]
    messages: tuple[JMessage, ...]


def load_configuration(path: str | Path) -> Level0Configuration:
    """Read and validate terminal/message data from a JSON file."""

    config_path = Path(path)
    try:
        with config_path.open("r", encoding="utf-8") as config_file:
            raw_config = json.load(config_file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in configuration file '{config_path}': {error.msg}.") from error
    except OSError as error:
        raise ValueError(f"Cannot read configuration file '{config_path}': {error}.") from error

    config_data = _require_object(raw_config, "Configuration")
    _require_exact_keys(config_data, {"terminals", "messages"}, "Configuration")
    terminal_records = _require_list(config_data["terminals"], "terminals")
    message_records = _require_list(config_data["messages"], "messages")

    terminals_by_name: dict[str, Terminal] = {}
    for index, raw_terminal in enumerate(terminal_records):
        context = f"terminals[{index}]"
        record = _require_object(raw_terminal, context)
        _require_allowed_keys(
            record,
            {"name", "npg_number", "net_number", "primary_mode", "secondary_mode"},
            {"name", "npg_number", "net_number"},
            context,
        )

        name = record["name"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"{context}.name must be a non-empty string.")
        if name in terminals_by_name:
            raise ValueError(f"Terminal name '{name}' is duplicated.")

        primary_mode = _parse_mode(
            PrimaryMode, record.get("primary_mode", "JTIDS_UNIT_PARTICIPANT"), f"{context}.primary_mode"
        )
        secondary_mode = _parse_mode(
            SecondaryMode, record.get("secondary_mode", "NONE"), f"{context}.secondary_mode"
        )

        try:
            terminal = Terminal(
                name=name,
                npg_number=record["npg_number"],
                net_number=record["net_number"],
                primary_mode=primary_mode,
                secondary_mode=secondary_mode,
            )
        except ValueError as error:
            raise ValueError(f"Invalid {context}: {error}") from error
        terminals_by_name[name] = terminal

    messages: list[JMessage] = []
    for index, raw_message in enumerate(message_records):
        context = f"messages[{index}]"
        record = _require_object(raw_message, context)
        _require_exact_keys(record, {"sender_terminal", "j_word_count"}, context)

        sender_name = record["sender_terminal"]
        if not isinstance(sender_name, str):
            raise ValueError(f"{context}.sender_terminal must be a terminal name string.")
        sender = terminals_by_name.get(sender_name)
        if sender is None:
            raise ValueError(
                f"{context}.sender_terminal refers to unknown terminal '{sender_name}'."
            )

        try:
            messages.append(JMessage(sender=sender, j_word_count=record["j_word_count"]))
        except ValueError as error:
            raise ValueError(f"Invalid {context}: {error}") from error

    return Level0Configuration(
        terminals=tuple(terminals_by_name.values()),
        messages=tuple(messages),
    )


def _parse_mode(mode_type: type[PrimaryMode] | type[SecondaryMode], value: Any, context: str):
    if not isinstance(value, str):
        raise ValueError(f"{context} must be an enum name string.")
    try:
        return mode_type[value]
    except KeyError as error:
        supported_values = ", ".join(mode.name for mode in mode_type)
        raise ValueError(f"{context} must be one of: {supported_values}.") from error


def _require_object(value: Any, context: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{context} must be a JSON object.")
    return value


def _require_list(value: Any, context: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{context} must be a JSON array.")
    return value


def _require_exact_keys(record: dict[str, Any], expected: set[str], context: str) -> None:
    _require_allowed_keys(record, expected, expected, context)


def _require_allowed_keys(
    record: dict[str, Any], allowed: set[str], required: set[str], context: str
) -> None:
    unknown = record.keys() - allowed
    missing = required - record.keys()
    if unknown:
        raise ValueError(f"{context} has unknown field(s): {', '.join(sorted(unknown))}.")
    if missing:
        raise ValueError(f"{context} is missing required field(s): {', '.join(sorted(missing))}.")
