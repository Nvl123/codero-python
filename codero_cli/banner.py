"""Banner logo ASCII Codero untuk tampilan CLI."""

from __future__ import annotations

import os
import shutil
import sys
import unicodedata

_LOGO_LINES = [
    '                                          .  @@@+',
    '                                           :@@@@@@',
    '           @@@@@@@    #@@@@@@.       .@@@@@@@-:.@@.   %@@@@@@.        @@@@@@    @@@@@@@',
    '     .  @@@@@@@@@@@@@@@@@@@@@@@@   @@@@@@@@@@@-:@@  @@@@@@@@@@@@   *@@@@@@@@@=@@@@@@@@@@@@',
    '    : *@@@:.....:#@@@-:......:@@@@@@@:......::=:@@@@@-.......:@@@*@@@-....:@@@@-.......:@@@+',
    '   = *@@-::@@@@@@@@#::=@@@@@@::-@@@:::@@@@@@*:=:@@@@::%@@@@@@:::@@@@::+@@@@@@+::*@@@@@@:::@@=',
    '   - @@+::@@@    @@::@@@   *@@::*@:::@@%   @@%-:@@@:-#@@@%%@@@=::@@::@@@   @@::#@@   @@@::*@@ =',
    '  +- @@=::@@     @@::@@@    @@-:*@:::@@    -@@::@@@:=::......:::-@@::@@:  @@@:-%@     @@::-@@ =',
    '   = @@@::+@@@@@@@@=::@@@@@@@%::%@%::*@@@@@@@::-@@@::*@@@@@@@@@@@@@::%@#   @@:::@@@@@@@:::@@@',
    '      @@@:::-@@@@@@@-:::@@@-:::@@@@@:::-@@#:::+@@+@@=:::=*@@@    @@::#@# : @@@-:::@@@-:::@@@',
    '       @@@@*:...:%@@@@@-:..:+@@@@ @@@@+:..:-@@@@   @@@@-:.:@@    @@::%@@ =.  @@@%::..:*@@@@',
    '         *@@@@@@@@@  @@@@@@@@@*     #@@@@@@@@@       @@@@@@@% -- @@@@@@        @@@@@@@@@=',
]

_COMPACT_LOGO_LINES = [
    r"  ____ ___  ____  _____ ____   ___  ",
    r" / ___/ _ \|  _ \| ____|  _ \ / _ \ ",
    r"| |  | | | | | | |  _| | |_) | | | |",
    r"| |__| |_| | |_| | |___|  _ <| |_| |",
    r" \____\___/|____/|_____|_| \_\ \___/",
]

_CYAN = "\033[96m"
_BOLD = "\033[1m"
_RESET = "\033[0m"


def _display_width(text: str) -> int:
    width = 0
    for char in text:
        if unicodedata.combining(char):
            continue
        width += 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
    return width


def _center_text(text: str, width: int) -> str:
    padding = max(0, (width - _display_width(text)) // 2)
    return " " * padding + text


def _fit_logo(width: int) -> list[str]:
    if width >= 100:
        lines = _LOGO_LINES
    elif width >= 40:
        lines = _COMPACT_LOGO_LINES
    else:
        return [_center_text("🐍 CODERO", width)]

    block_width = max(_display_width(line) for line in lines)
    left_pad = " " * max(0, (width - block_width) // 2)
    return [left_pad + line.rstrip() for line in lines]


def _supports_ansi() -> bool:
    if os.environ.get("NO_COLOR") is not None:
        return False
    if not getattr(sys.stdout, "isatty", lambda: False)():
        return False
    if os.name == "nt":
        try:
            import ctypes

            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                return False
            return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))
        except Exception:
            return False
    return os.environ.get("TERM", "") != "dumb"


def print_logo(subtitle: str | None = None) -> None:
    """Cetak logo ASCII Codero yang menyesuaikan lebar terminal."""
    color = _supports_ansi()
    width = shutil.get_terminal_size(fallback=(100, 24)).columns
    logo = "\n".join(_fit_logo(width))
    print(f"{_CYAN}{logo}{_RESET}" if color else logo)

    if subtitle:
        teks = _center_text(f"🐍 {subtitle}", width)
        print(f"\n{_BOLD}{teks}{_RESET}" if color else f"\n{teks}")
    print()
    sys.stdout.flush()
