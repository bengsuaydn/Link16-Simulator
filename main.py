"""Entry point for the TSA Level 0 graphical and console interfaces."""

import argparse
import sys
from pathlib import Path
from typing import Sequence

from config.loader import load_configuration
from core.level0_simulation import run_level0_simulation


DEFAULT_CONFIGURATION = Path(__file__).parent / "config" / "level0-example.json"


def _run_console(configuration_path: Path) -> int:
    try:
        configuration = load_configuration(configuration_path)
        results = run_level0_simulation(
            terminals=configuration.terminals,
            messages=configuration.messages,
        )
    except ValueError as error:
        print(f"Yapılandırma hatası: {error}", file=sys.stderr)
        return 2

    print("TSA Level 0 - Basit Simülasyon")
    print(f"Terminal sayısı: {len(configuration.terminals)}")
    print(f"J mesajı sayısı: {len(configuration.messages)}")

    for index, result in enumerate(results, start=1):
        message = result.signal_message.j_message
        header = result.signal_message.header
        matching_names = [terminal.name for terminal in result.matching_terminals]
        print(f"\nSignal Message {index}")
        print(f"  Gönderen: {message.sender.name}")
        print(f"  J-word sayısı: {message.j_word_count}")
        print(f"  Ağ kimliği: NPG {header.npg_number}, NET {header.net_number}")
        print(f"  Aynı NPG/NET ile eşleşen terminaller: {', '.join(matching_names) or 'Yok'}")

    print("\nNot: NPG/NET eşleşmesi, başarılı radyo iletimi veya mesajın alındığı anlamına gelmez.")
    return 0


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Link 16 TSA Level 0 prototipi.")
    parser.add_argument(
        "configuration",
        nargs="?",
        type=Path,
        default=DEFAULT_CONFIGURATION,
        help="JSON yapılandırma dosyası (varsayılan: örnek yapılandırma).",
    )
    parser.add_argument(
        "--console",
        action="store_true",
        help="Grafik arayüz yerine terminal çıktısını kullan.",
    )
    args = parser.parse_args(arguments)

    if args.console:
        return _run_console(args.configuration)

    from gui.level0_app import launch

    launch(args.configuration)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
