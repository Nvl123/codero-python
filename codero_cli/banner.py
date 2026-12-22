"""Banner logo ASCII Codero untuk tampilan CLI."""

from __future__ import annotations

import os
import sys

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

_CYAN = "\033[96m"
_BOLD = "\033[1m"
_RESET = "\033[0m"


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
    """Cetak logo ASCII Codero, dengan warna bila terminal mendukung."""
    color = _supports_ansi()
    logo = "\n".join(_LOGO_LINES)
    print(f"{_CYAN}{logo}{_RESET}" if color else logo)

    if subtitle:
        teks = f"  🐍 {subtitle}"
        print(f"\n{_BOLD}{teks}{_RESET}" if color else f"\n{teks}")
    print()
    sys.stdout.flush()
