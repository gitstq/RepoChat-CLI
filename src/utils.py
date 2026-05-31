#!/usr/bin/env python3
"""
Utility functions for RepoChat-CLI.
Provides colored console output with zero external dependencies.
"""

import os
import sys
import time
import math


class ConsoleOutput:
    """Lightweight console output with ANSI color support."""

    # ANSI color codes
    COLORS = {
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "magenta": "\033[95m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "reset": "\033[0m",
    }

    def __init__(self):
        self._color_enabled = self._detect_color_support()

    def _detect_color_support(self):
        """Detect if terminal supports ANSI colors."""
        if os.environ.get("NO_COLOR"):
            return False
        if os.environ.get("TERM") == "dumb":
            return False
        if sys.platform == "win32":
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                return kernel32.GetConsoleMode(kernel32.GetStdHandle(-11)) & 0x0004
            except Exception:
                return os.environ.get("ANSICON") or os.environ.get("WT_SESSION")
        return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

    def _format(self, text):
        """Parse and format text with [tag]content[/tag] markup."""
        if not self._color_enabled:
            # Strip all tags
            import re
            return re.sub(r"\[/?\w+\]", "", text)

        result = []
        i = 0
        while i < len(text):
            if text[i] == "[":
                # Find closing bracket
                end = text.find("]", i)
                if end == -1:
                    result.append(text[i])
                    i += 1
                    continue

                tag = text[i + 1:end]
                if tag.startswith("/"):
                    # Closing tag
                    result.append(self.COLORS.get("reset", ""))
                else:
                    # Opening tag
                    color = self.COLORS.get(tag, "")
                    if color:
                        result.append(color)
                    else:
                        result.append(text[i:end + 1])
                i = end + 1
            else:
                result.append(text[i])
                i += 1

        # Ensure reset at end
        result.append(self.COLORS["reset"])
        return "".join(result)

    def print(self, text="", end="\n"):
        """Print formatted text to console."""
        formatted = self._format(text)
        print(formatted, end=end, flush=True)


# Global console instance
console = ConsoleOutput()


def print_banner():
    """Print RepoChat-CLI banner."""
    banner = """
[bold cyan]╔══════════════════════════════════════════════════════╗[/bold cyan]
[bold cyan]║[/bold cyan]  [bold green]🦞 RepoChat-CLI[/bold green]                                    [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]  [dim]AI Code Repository Intelligent Q&A Engine[/dim]          [bold cyan]║[/bold cyan]
[bold cyan]║[/bold cyan]  [dim]Lightweight • Zero Dependencies • Privacy First[/dim]     [bold cyan]║[/bold cyan]
[bold cyan]╚══════════════════════════════════════════════════════╝[/bold cyan]
"""
    console.print(banner)


def format_size(size_bytes):
    """Format file size in human-readable format."""
    if size_bytes < 1024:
        return f"{size_bytes}B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f}KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f}MB"


def format_number(n):
    """Format number with comma separators."""
    return f"{n:,}"


def progress_bar(current, total, width=30, label=""):
    """Display a progress bar in terminal."""
    if total == 0:
        return
    ratio = current / total
    filled = int(width * ratio)
    empty = width - filled
    bar = "█" * filled + "░" * empty
    percent = ratio * 100
    sys.stdout.write(f"\r  {label} [{bar}] {percent:.1f}%")
    sys.stdout.flush()


def timer():
    """Context manager for timing operations."""
    class Timer:
        def __init__(self):
            self.start = 0
            self.end = 0
            self.elapsed = 0

        def __enter__(self):
            self.start = time.time()
            return self

        def __exit__(self, *args):
            self.end = time.time()
            self.elapsed = self.end - self.start

    return Timer()
