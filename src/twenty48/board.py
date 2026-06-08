"""The 2048 board logic — pure and deterministic (randomness is injectable).

A move is implemented as "merge every row to the left" applied to a transformed
view of the grid: right = reverse rows, up = transpose, down = transpose+reverse.
Keeping this separate from the UI makes the whole game trivially unit-testable.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

SIZE = 4
Grid = list[list[int]]
DIRECTIONS = ("up", "down", "left", "right")


def empty_grid(size: int = SIZE) -> Grid:
    return [[0] * size for _ in range(size)]


def merge_left(row: list[int]) -> tuple[list[int], int]:
    """Slide a single row left, merging equal neighbors once. Returns (row, gained)."""
    tiles = [x for x in row if x]
    out: list[int] = []
    gained = 0
    i = 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            value = tiles[i] * 2
            out.append(value)
            gained += value
            i += 2
        else:
            out.append(tiles[i])
            i += 1
    out += [0] * (len(row) - len(out))
    return out, gained


def _transpose(grid: Grid) -> Grid:
    return [list(col) for col in zip(*grid)]


def _reverse_rows(grid: Grid) -> Grid:
    return [list(reversed(row)) for row in grid]


def slide(grid: Grid, direction: str) -> tuple[Grid, int, bool]:
    """Slide the whole grid. Returns (new_grid, gained_score, moved)."""
    if direction == "left":
        view = grid
    elif direction == "right":
        view = _reverse_rows(grid)
    elif direction == "up":
        view = _transpose(grid)
    elif direction == "down":
        view = _reverse_rows(_transpose(grid))
    else:
        raise ValueError(f"unknown direction {direction!r}")

    merged: Grid = []
    total = 0
    for row in view:
        new_row, gained = merge_left(row)
        merged.append(new_row)
        total += gained

    if direction == "left":
        out = merged
    elif direction == "right":
        out = _reverse_rows(merged)
    elif direction == "up":
        out = _transpose(merged)
    else:  # down
        out = _transpose(_reverse_rows(merged))

    return out, total, out != grid


@dataclass
class Game:
    grid: Grid = field(default_factory=empty_grid)
    score: int = 0
    won: bool = False
    over: bool = False
    target: int = 2048
    rng: random.Random = field(default_factory=random.Random)

    def __post_init__(self) -> None:
        if all(cell == 0 for row in self.grid for cell in row):
            self.spawn()
            self.spawn()

    # --- state ------------------------------------------------------------
    @property
    def max_tile(self) -> int:
        return max(cell for row in self.grid for cell in row)

    def has_moves(self) -> bool:
        if any(cell == 0 for row in self.grid for cell in row):
            return True
        return any(slide(self.grid, d)[2] for d in DIRECTIONS)

    # --- actions ----------------------------------------------------------
    def spawn(self) -> bool:
        """Place a new tile (2 with 90% chance, else 4) on a random empty cell."""
        empties = [(r, c) for r in range(SIZE) for c in range(SIZE) if self.grid[r][c] == 0]
        if not empties:
            return False
        r, c = self.rng.choice(empties)
        self.grid[r][c] = 4 if self.rng.random() < 0.1 else 2
        return True

    def move(self, direction: str) -> bool:
        """Apply a move. Returns True if anything changed (and a tile spawned)."""
        if self.over:
            return False
        new_grid, gained, moved = slide(self.grid, direction)
        if not moved:
            return False
        self.grid = new_grid
        self.score += gained
        self.spawn()
        if self.max_tile >= self.target:
            self.won = True
        if not self.has_moves():
            self.over = True
        return True
