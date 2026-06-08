"""Convenience entry point so you can play without installing.

    python main.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from twenty48.cli import app  # noqa: E402

if __name__ == "__main__":
    app()
