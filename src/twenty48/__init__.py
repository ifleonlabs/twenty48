"""twenty48 — 2048 in your terminal (a Textual TUI game)."""

from .board import Game, merge_left, slide

__version__ = "0.1.0"

__all__ = ["Game", "slide", "merge_left"]
