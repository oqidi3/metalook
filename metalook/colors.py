"""Colores ANSI con apagado seguro."""

from __future__ import annotations

try:
    from colorama import Fore, Style, init as colorama_init
except ImportError:
    Fore = Style = None  # type: ignore
    colorama_init = None  # type: ignore


class Colors:
    enabled = True

    @classmethod
    def init(cls, enabled: bool) -> None:
        cls.enabled = bool(enabled) and Fore is not None
        if cls.enabled and colorama_init is not None:
            try:
                colorama_init(autoreset=True)
            except Exception:
                cls.enabled = False

    @classmethod
    def paint(cls, text: str, color) -> str:
        if not cls.enabled or Fore is None or Style is None or color is None:
            return text
        return f"{color}{text}{Style.RESET_ALL}"

    @classmethod
    def green(cls, t: str) -> str:
        return cls.paint(t, getattr(Fore, "GREEN", None))

    @classmethod
    def blue(cls, t: str) -> str:
        return cls.paint(t, getattr(Fore, "BLUE", None))

    @classmethod
    def yellow(cls, t: str) -> str:
        return cls.paint(t, getattr(Fore, "YELLOW", None))

    @classmethod
    def red(cls, t: str) -> str:
        return cls.paint(t, getattr(Fore, "RED", None))

    @classmethod
    def cyan(cls, t: str) -> str:
        return cls.paint(t, getattr(Fore, "CYAN", None))

    @classmethod
    def magenta(cls, t: str) -> str:
        return cls.paint(t, getattr(Fore, "MAGENTA", None))
